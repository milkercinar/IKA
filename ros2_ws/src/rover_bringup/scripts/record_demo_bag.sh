#!/usr/bin/env bash
# Record a simulation drive for Ground Station replay demos (sqlite3 rosbag2).
#
#   ros2 run rover_bringup record_demo_bag.sh [output_dir]   # Ctrl-C stops recording
#
# Records what the Gateway needs (pose, odometry, vehicle status, battery) plus
# the map products, scan, TF and /clock for an RViz replay. The raw LiDAR cloud
# (~27 MB/s) and camera images are left out so the bag stays small enough to
# hand over (~0.8 MB/s, mostly the live /mapping/points; zip shrinks it to ~25 %). Record with the GPU/GUI simulation: a headless software
# rendered sim runs at ~0.3x real time and the bag then replays at that pace.
set -euo pipefail

output="${1:-sim_drive_$(date +%Y%m%d_%H%M%S)}"
if [[ -e "${output}" ]]; then
  echo "refusing to overwrite existing ${output}" >&2
  exit 1
fi

exec ros2 bag record -o "${output}" \
  /clock /tf /tf_static /robot_description \
  /localization/pose /localization/odometry \
  /vehicle/status /vehicle/battery /cmd_vel \
  /mapping/map /mapping/traversability /mapping/points \
  /sensors/lidar/scan /sensors/gnss/fix
