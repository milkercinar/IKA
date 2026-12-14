#!/usr/bin/env bash
# R17 colour yard capture (simulation only): generate the world, run Gazebo Fortress headless with the private
# /sim/r17 bridge, capture one synchronized set, stop everything this script started.
# Usage: r17_run_yard.sh OUT_DIR   (one Gazebo at a time: do not run while another simulation runs)
set -u
OUT="$1"
HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$OUT/world"
set +u; source /opt/ros/humble/setup.bash; set -u
python3 "$HERE/r17_color_yard.py" "$OUT/world" || exit 1
export IGN_PARTITION="r17_yard_$$" ROS_DOMAIN_ID="${R17_DOMAIN:-87}"
ruby "$(command -v ign)" gazebo -s -r --headless-rendering -v 2 "$OUT/world/r17_color_yard.sdf" --force-version 6 \
  > "$OUT/gazebo.log" 2>&1 &
GZ=$!
ros2 run ros_gz_bridge parameter_bridge --ros-args -p config_file:="$OUT/world/bridge.yaml" > "$OUT/bridge.log" 2>&1 &
BR=$!
python3 "$HERE/r17_capture.py" "$OUT" "$OUT/world/renders.yaml" "${R17_WARMUP:-4}"
RC=$?
kill $BR 2>/dev/null; kill $GZ 2>/dev/null
sleep 2
kill -9 $BR $GZ 2>/dev/null
pkill -f "[r]17_color_yard.sdf" 2>/dev/null
exit $RC
