#!/usr/bin/env python3
"""Run EXP_FUSION_003 recordings (host side, repository root). For each run of scenario.yaml: fresh
headless Gazebo, test objects, detection + colorizer nodes, then a constant /cmd_vel command while
recording detections (record_detection_scans.py) and colorized clouds (record_colorized_clouds.py).

    python3 ai/experiments/EXP_FUSION_003/run_exp.py            # all runs
    python3 ai/experiments/EXP_FUSION_003/run_exp.py V1         # a subset
Output: $IKA_DATA_ROOT/experiments/EXP_FUSION_003/<run>/{detections,colorized}/*.npz (outside Git).
EXP_FUSION_004 reuses main() with its own folder (scenario.yaml and output name).
"""

from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import time

import yaml

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
DATA = Path(os.environ.get("IKA_DATA_ROOT", Path.home() / "ika_data"))
COMPOSE = ["docker", "compose", "--env-file", ".env", "-f", "docker/docker-compose.yml",
           "-f", "docker/docker-compose.override.yml"]
SIM, AI = "ika-exp3-sim", "ika-exp3-ai"
ROS = "source /opt/ros/humble/setup.bash"


def sh(args, **kw):
    return subprocess.run(args, cwd=ROOT, check=True, text=True, **kw)


def sim_exec(cmd: str) -> str:
    return sh(["docker", "exec", SIM, "bash", "-lc", f"{ROS}; export IGN_PARTITION=$GZ_PARTITION; {cmd}"],
              capture_output=True).stdout


def create(req: str, name: str) -> None:
    out = sim_exec(f"ign service -s /world/ika_survey_field/create --reqtype ignition.msgs.EntityFactory "
                   f"--reptype ignition.msgs.Boolean --timeout 60000 --req '{req}'")
    if "data: true" not in out:
        raise SystemExit(f"spawn {name} failed: {out}")


def spawn_scene(scenario: dict) -> None:
    for cls, (x, y) in scenario["objects"].items():
        # face the start of the path (yaw pi: towards -x)
        create(f'sdf_filename: "{scenario["models"][cls]["uri"]}", name: "exp3_{cls}", allow_renaming: false, '
               f'pose: {{position: {{x: {x}, y: {y}, z: 0}}, orientation: {{z: 1.0, w: 0.0}}}}', cls)
    box = scenario["red_box"]
    sx, sy, sz = box["size"]
    sdf = (f'<sdf version=\\"1.8\\"><model name=\\"exp3_red_box\\"><static>true</static><link name=\\"l\\">'
           f'<collision name=\\"c\\"><geometry><box><size>{sx} {sy} {sz}</size></box></geometry></collision>'
           f'<visual name=\\"v\\"><geometry><box><size>{sx} {sy} {sz}</size></box></geometry>'
           f'<material><ambient>1 0 0 1</ambient><diffuse>1 0 0 1</diffuse></material></visual></link></model></sdf>')
    cx, cy, cz = box["center"]
    create(f'sdf: "{sdf}", pose: {{position: {{x: {cx}, y: {cy}, z: {cz}}}}}', "red_box")


def stop() -> None:
    subprocess.run(["docker", "stop", AI, SIM], cwd=ROOT, capture_output=True)
    subprocess.run(["docker", "rm", AI, SIM], cwd=ROOT, capture_output=True)


def main(here: Path = HERE) -> None:
    scenario = yaml.safe_load((here / "scenario.yaml").read_text(encoding="utf-8"))
    selected = sys.argv[1:] or list(scenario["runs"])
    stop()
    print("building ROS workspace (outside the repository)")
    sh(COMPOSE + ["--profile", "sim", "run", "--rm", "-e", "ROVER_MODE=gazebo", "-v", f"{DATA}:/data/ika", "sim", "bash", "-lc",
                  f"{ROS} && colcon --log-base /data/ika/demo_ws/log build --base-paths /workspace/IKA/ros2_ws/src "
                  "--build-base /data/ika/demo_ws/build --install-base /data/ika/demo_ws/install >/tmp/b.log 2>&1 || tail -20 /tmp/b.log"])
    for name in selected:
        run = scenario["runs"][name]
        out = f"/data/ika/experiments/{here.name}/{name}"
        print(f"{name}: starting headless Gazebo, objects, detector + colorizer")
        try:
            sh(COMPOSE + ["--profile", "sim", "run", "-d", "--name", SIM, "-e", "ROVER_MODE=gazebo",
                          "-e", "IGN_FUEL_CACHE_PATH=/data/ika/fuel_cache", "-v", f"{DATA}:/data/ika", "sim", "bash", "-lc",
                          f"{ROS} && source /data/ika/demo_ws/install/setup.bash && ros2 launch rover_bringup sim.launch.py headless:=true"],
               capture_output=True)
            time.sleep(40)
            # A run may override the scene (EXP_FUSION_005); otherwise the scenario defaults are used.
            spawn_scene({**scenario, **{k: run[k] for k in ("objects", "red_box") if k in run}})
            sh(COMPOSE + ["--profile", "ai", "run", "-d", "--name", AI, "-e", "ROVER_MODE=gazebo", "-e", "IKA_DATA_ROOT=/data/ika",
                          "-v", f"{DATA}:/data/ika", "ai", "bash", "-lc",
                          f"{ROS}; W=$(mktemp -d); cd $W && colcon build --base-paths /workspace/IKA/ros2_ws/src "
                          "--packages-select rover_perception >/tmp/b.log 2>&1; source install/setup.bash; "
                          "(ros2 launch rover_perception detections.launch.py use_sim_time:=true model:=finetuned >/tmp/det.log 2>&1 &); "
                          "ros2 launch rover_perception colorized_points.launch.py use_sim_time:=true >/tmp/col.log 2>&1"],
               capture_output=True)
            time.sleep(45)  # detector start-up and GLIM map frame
            start, end = run["record"]
            subprocess.run(["docker", "exec", AI, "bash", "-lc", f"rm -rf {out}"], cwd=ROOT, check=True)
            sh(["docker", "exec", "-d", SIM, "bash", "-lc",
                f"{ROS}; timeout {run['drive_s']} ros2 topic pub -r 20 /cmd_vel geometry_msgs/msg/Twist "
                f"'{{linear: {{x: {run['linear']}}}, angular: {{z: {run['angular']}}}}}' >/dev/null"])
            time.sleep(start)
            duration = end - start
            result = sh(["docker", "exec", AI, "bash", "-lc",
                         f"{ROS}; (python3 /workspace/IKA/ai/tools/record_detection_scans.py --count 100000 --timeout-s {duration} "
                         f"--out {out}/detections > /tmp/rd.log 2>&1 &); "
                         f"python3 /workspace/IKA/ai/tools/record_colorized_clouds.py --duration-s {duration} --out {out}/colorized; "
                         "sleep 6; cat /tmp/rd.log | tail -1"], capture_output=True)
            print("  " + " | ".join(result.stdout.strip().splitlines()[-2:]))
            time.sleep(max(0, run["drive_s"] - end) + 2)
        finally:
            stop()
    print(f"done: {DATA}/experiments/{here.name}")


if __name__ == "__main__":
    main()
