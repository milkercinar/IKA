#!/usr/bin/env bash
# Diagnostic regression test: prove the selected Humble Collision Monitor binary
# ignores a stale scan and passes a nonzero command. Run only in an isolated ROS
# domain/container. A PASS here proves the downstream safety interlock is needed.

set -euo pipefail

test_dir="$(mktemp -d)"
monitor_pid=""

cleanup() {
  if [[ -n "${monitor_pid}" ]]; then
    kill "${monitor_pid}" 2>/dev/null || true
  fi
  rm -rf "${test_dir}"
}
trap cleanup EXIT

params_file="${1:-$(ros2 pkg prefix rover_navigation)/share/rover_navigation/config/safe_control_simulation.yaml}"

ros2 run nav2_collision_monitor collision_monitor \
  --ros-args --params-file "${params_file}" -p use_sim_time:=false \
  >"${test_dir}/collision.log" 2>&1 &
monitor_pid=$!
sleep 2

ros2 lifecycle set /collision_monitor configure >/dev/null
ros2 lifecycle set /collision_monitor activate >/dev/null
sleep 2

ros2 topic pub /sensors/lidar/scan sensor_msgs/msg/LaserScan \
  "{header: {stamp: {sec: 1, nanosec: 0}, frame_id: base_link}, angle_min: 0.0, angle_max: 0.1, angle_increment: 0.1, range_min: 0.1, range_max: 10.0, ranges: [5.0, 5.0]}" \
  --once >/dev/null
sleep 2

timeout 12 ros2 topic echo /cmd_vel geometry_msgs/msg/Twist --once \
  >"${test_dir}/cmd_out.txt" 2>&1 &
echo_pid=$!
sleep 3

ros2 topic pub /cmd_vel_smoothed geometry_msgs/msg/Twist \
  "{linear: {x: 0.2}, angular: {z: 0.1}}" --once >/dev/null
wait "${echo_pid}"

grep -q "Ignoring the source" "${test_dir}/collision.log"
grep -q "x: 0.2" "${test_dir}/cmd_out.txt"
grep -q "z: 0.1" "${test_dir}/cmd_out.txt"

echo "PASS: Humble stale LiDAR source was ignored and nonzero command passed through."
echo "This is expected fail-open evidence; rover_vehicle freshness interlocks remain mandatory."
