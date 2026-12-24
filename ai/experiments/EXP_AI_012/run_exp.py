#!/usr/bin/env python3
"""EXP_AI_012 runs (host side, repository root): for each natural terrain of scenario.yaml, a fresh headless
simulation in that world with the rover at the manifest start, detector on (sim.launch.py detections:=true),
the test person and backpack spawned on the ground at the planned positions, then either a camera snapshot
(setup check) or a recording of detections with LiDAR scans and ground truth (record_detection_scans.py).

    python3 ai/experiments/EXP_AI_012/run_exp.py snapshot [hills rocky forest]
    python3 ai/experiments/EXP_AI_012/run_exp.py record   [hills rocky forest]
Output: $IKA_DATA_ROOT/experiments/EXP_AI_012/<terrain>/{snapshot.jpg,detections/*.npz} (outside Git).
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
SIM = "ika-exp12-sim"
ROS = "source /opt/ros/humble/setup.bash; source /data/ika/demo_ws/install/setup.bash"
SHARE = "/data/ika/demo_ws/install/rover_simulation/share/rover_simulation"
RECORD_SCANS = 60


def sh(args, **kw):
    return subprocess.run(args, cwd=ROOT, check=True, text=True, **kw)


def sim_exec(cmd: str, check=True) -> str:
    return subprocess.run(["docker", "exec", SIM, "bash", "-lc", f"{ROS}; export IGN_PARTITION=$GZ_PARTITION; {cmd}"],
                          cwd=ROOT, check=check, text=True, capture_output=True).stdout


def spawn(name, uri, xyz, face_xy):
    x, y, z = xyz
    yaw = math.atan2(face_xy[1] - y, face_xy[0] - x)
    req = (f'sdf_filename: "{uri}", name: "{name}", allow_renaming: false, '
           f'pose: {{position: {{x: {x}, y: {y}, z: {z}}}, orientation: {{z: {math.sin(yaw / 2):.6f}, w: {math.cos(yaw / 2):.6f}}}}}')
    out = sim_exec(f"ign service -s /world/ika_survey_field/create --reqtype ignition.msgs.EntityFactory "
                   f"--reptype ignition.msgs.Boolean --timeout 60000 --req '{req}'")
    if "data: true" not in out:
        raise SystemExit(f"spawn {name} failed: {out}")


SNAPSHOT = r'''
import rclpy, numpy as np, cv2, sys
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
rclpy.init(); n = rclpy.create_node("exp12_snapshot"); got = []
n.create_subscription(Image, "/sensors/camera/front/image_raw", got.append, qos_profile_sensor_data)
while not got: rclpy.spin_once(n, timeout_sec=0.5)
m = got[-1]; a = np.frombuffer(m.data, np.uint8).reshape(m.height, m.width, -1)
cv2.imwrite(sys.argv[1], cv2.cvtColor(a, cv2.COLOR_RGB2BGR) if m.encoding == "rgb8" else a)
'''


def main():
    mode = sys.argv[1]
    scenario = yaml.safe_load((HERE / "scenario.yaml").read_text(encoding="utf-8"))
    names = sys.argv[2:] or list(scenario["terrains"])
    subprocess.run(["docker", "rm", "-f", SIM], cwd=ROOT, capture_output=True)
    for name in names:
        t = scenario["terrains"][name]
        sx, sy, sz, syaw = t["start"]
        out = f"/data/ika/experiments/EXP_AI_012/{name}"
        print(f"{name}: {t['world']} start {t['start']}")
        try:
            sh(COMPOSE + ["--profile", "sim", "run", "-d", "--name", SIM, "-e", "ROVER_MODE=gazebo", "-e", "IKA_DATA_ROOT=/data/ika",
                          "-e", "IGN_FUEL_CACHE_PATH=/data/ika/fuel_cache", "-v", f"{DATA}:/data/ika", "sim", "bash", "-lc",
                          f"{ROS} && ros2 launch rover_bringup sim.launch.py headless:=true detections:=true "
                          f"world:={SHARE}/worlds/{t['world']} x:={sx} y:={sy} z:={sz} yaw:={syaw} > /tmp/sim.log 2>&1"],
               capture_output=True)
            time.sleep(50)
            for cls, xyz in t["objects"].items():
                spawn(f"exp12_{cls}", scenario["models"][cls]["uri"], xyz, (sx, sy))
            time.sleep(15)
            subprocess.run(["docker", "exec", SIM, "bash", "-lc", f"mkdir -p {out}"], cwd=ROOT, check=True)
            if mode == "snapshot":
                (DATA / "experiments" / "EXP_AI_012").mkdir(parents=True, exist_ok=True)
                (DATA / "experiments" / "EXP_AI_012" / "snapshot.py").write_text(SNAPSHOT)
                sim_exec(f"python3 /data/ika/experiments/EXP_AI_012/snapshot.py {out}/snapshot.jpg")
                print("  " + sim_exec("timeout 5 ros2 topic echo --once /perception/detections 2>/dev/null | grep -E 'class_id|score' | tr -s ' ' | tr '\\n' ' '", check=False))
            else:
                subprocess.run(["docker", "exec", SIM, "bash", "-lc", f"rm -rf {out}/detections"], cwd=ROOT, check=True)
                res = sh(["docker", "exec", SIM, "bash", "-lc",
                          f"{ROS}; python3 /workspace/IKA/ai/tools/record_detection_scans.py --count {RECORD_SCANS} "
                          f"--timeout-s 240 --out {out}/detections"], capture_output=True)
                print("  " + res.stdout.strip().splitlines()[-1])
        finally:
            subprocess.run(["docker", "rm", "-f", SIM], cwd=ROOT, capture_output=True)


if __name__ == "__main__":
    main()
