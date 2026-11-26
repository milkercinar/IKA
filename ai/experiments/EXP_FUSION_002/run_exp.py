#!/usr/bin/env python3
"""Run EXP_FUSION_002 recordings (host side, repository root): headless Gazebo + detection node,
then per configuration of scenario.yaml spawn the test objects, record scans, remove the objects.

    python3 ai/experiments/EXP_FUSION_002/run_exp.py            # all configurations
    python3 ai/experiments/EXP_FUSION_002/run_exp.py C1 C3      # a subset
Output: $IKA_DATA_ROOT/experiments/EXP_FUSION_002/<config>/scan_*.npz (outside Git).
"""

from __future__ import annotations

import math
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
SIM, AI = "ika-exp-sim", "ika-exp-ai"
ROS = "source /opt/ros/humble/setup.bash"


def sh(args, **kw):
    return subprocess.run(args, cwd=ROOT, check=True, text=True, **kw)


def sim_exec(cmd: str) -> str:
    return sh(["docker", "exec", SIM, "bash", "-lc", f"{ROS}; export IGN_PARTITION=$GZ_PARTITION; {cmd}"],
              capture_output=True).stdout


def entity(name, uri, x, y):
    yaw = math.atan2(-y, -x)  # face the rover at the origin
    req = (f'sdf_filename: "{uri}", name: "{name}", allow_renaming: false, '
           f'pose: {{position: {{x: {x}, y: {y}, z: 0}}, orientation: {{z: {math.sin(yaw / 2):.6f}, w: {math.cos(yaw / 2):.6f}}}}}')
    out = sim_exec(f"ign service -s /world/ika_survey_field/create --reqtype ignition.msgs.EntityFactory "
                   f"--reptype ignition.msgs.Boolean --timeout 60000 --req '{req}'")
    if "data: true" not in out:
        raise SystemExit(f"spawn {name} failed: {out}")


def remove(name):
    sim_exec(f"ign service -s /world/ika_survey_field/remove --reqtype ignition.msgs.Entity "
             f"--reptype ignition.msgs.Boolean --timeout 10000 --req 'name: \"{name}\" type: MODEL'")


def main() -> None:
    scenario = yaml.safe_load((HERE / "scenario.yaml").read_text(encoding="utf-8"))
    selected = sys.argv[1:] or list(scenario["configurations"])
    out_root = DATA / "experiments" / "EXP_FUSION_002"
    subprocess.run(["docker", "rm", "-f", SIM, AI], cwd=ROOT, capture_output=True)
    print("building ROS workspace (outside the repository)")
    sh(COMPOSE + ["--profile", "sim", "run", "--rm", "-e", "ROVER_MODE=gazebo", "-v", f"{DATA}:/data/ika", "sim", "bash", "-lc",
                  f"{ROS} && colcon --log-base /data/ika/demo_ws/log build --base-paths /workspace/IKA/ros2_ws/src "
                  "--build-base /data/ika/demo_ws/build --install-base /data/ika/demo_ws/install >/tmp/b.log 2>&1 || tail -20 /tmp/b.log"])
    print("starting headless Gazebo and the detection node (model:=finetuned)")
    sh(COMPOSE + ["--profile", "sim", "run", "-d", "--name", SIM, "-e", "ROVER_MODE=gazebo",
                  "-e", "IGN_FUEL_CACHE_PATH=/data/ika/fuel_cache", "-v", f"{DATA}:/data/ika", "sim", "bash", "-lc",
                  f"{ROS} && source /data/ika/demo_ws/install/setup.bash && ros2 launch rover_bringup sim.launch.py headless:=true"],
       capture_output=True)
    sh(COMPOSE + ["--profile", "ai", "run", "-d", "--name", AI, "-e", "ROVER_MODE=gazebo", "-e", "IKA_DATA_ROOT=/data/ika",
                  "-v", f"{DATA}:/data/ika", "ai", "bash", "-lc",
                  f"{ROS}; W=$(mktemp -d); cd $W && colcon build --base-paths /workspace/IKA/ros2_ws/src "
                  "--packages-select rover_perception >/tmp/b.log 2>&1; source install/setup.bash; "
                  "ros2 launch rover_perception detections.launch.py use_sim_time:=true model:=finetuned"],
       capture_output=True)
    time.sleep(60)  # world, GLIM map frame and the detector start-up
    try:
        for config in selected:
            placed = []
            for cls, (x, y) in scenario["configurations"][config].items():
                name = f"exp_{cls}_{config}"
                entity(name, scenario["models"][cls]["uri"], x, y)
                placed.append(name)
            time.sleep(6)
            print(f"{config}: recording")
            result = sh(["docker", "exec", AI, "bash", "-lc",
                         f"{ROS}; python3 /workspace/IKA/ai/tools/record_detection_scans.py "
                         f"--count {scenario['scans_per_configuration']} --out /data/ika/experiments/EXP_FUSION_002/{config}"],
                        capture_output=True)
            print("  " + result.stdout.strip().splitlines()[-1])
            for name in placed:
                remove(name)
            time.sleep(3)
    finally:
        subprocess.run(["docker", "stop", AI, SIM], cwd=ROOT, capture_output=True)
        subprocess.run(["docker", "rm", AI, SIM], cwd=ROOT, capture_output=True)
    print(f"done: {out_root}")


if __name__ == "__main__":
    main()
