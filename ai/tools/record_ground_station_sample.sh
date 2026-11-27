#!/usr/bin/env bash
# Record the Ground Station sample package (MVP I11) from a headless simulation, host side:
#   bash ai/tools/record_ground_station_sample.sh [out_dir_in_repo]   (default ai/samples/ground_station_v0.1)
# Headless Gazebo + test objects (spawn_test_objects.sh) + detection (model:=finetuned) and colorizer
# nodes. The rover first faces the test objects (dense detections), then turns slowly in place so the
# accumulated map covers more ground; the map is thinned to one point per 10 cm voxel.
set -euo pipefail
cd "$(dirname "$0")/../.."
OUT="${1:-ai/samples/ground_station_v0.1}"
COMPOSE=(docker compose --env-file .env -f docker/docker-compose.yml -f docker/docker-compose.override.yml)
DATA="${IKA_DATA_ROOT:-$HOME/ika_data}"
SIM=ika-sample-sim; AI=ika-sample-ai
cleanup() { docker stop "$AI" "$SIM" >/dev/null 2>&1 || true; docker rm "$AI" "$SIM" >/dev/null 2>&1 || true; }
trap cleanup EXIT
cleanup
"${COMPOSE[@]}" --profile sim run --rm -e ROVER_MODE=gazebo -v "$DATA":/data/ika sim bash -lc \
  'source /opt/ros/humble/setup.bash && colcon --log-base /data/ika/demo_ws/log build --base-paths /workspace/IKA/ros2_ws/src \
     --build-base /data/ika/demo_ws/build --install-base /data/ika/demo_ws/install >/tmp/b.log 2>&1 || { tail -20 /tmp/b.log; exit 1; }'
"${COMPOSE[@]}" --profile sim run -d --name "$SIM" -e ROVER_MODE=gazebo -e IGN_FUEL_CACHE_PATH=/data/ika/fuel_cache \
  -v "$DATA":/data/ika sim bash -lc \
  'source /opt/ros/humble/setup.bash && source /data/ika/demo_ws/install/setup.bash && ros2 launch rover_bringup sim.launch.py headless:=true' >/dev/null
sleep 40
docker exec "$SIM" bash -lc 'source /opt/ros/humble/setup.bash && bash /workspace/IKA/ai/tools/spawn_test_objects.sh'
"${COMPOSE[@]}" --profile ai run -d --name "$AI" -e ROVER_MODE=gazebo -e IKA_DATA_ROOT=/data/ika -v "$DATA":/data/ika ai bash -lc \
  'source /opt/ros/humble/setup.bash; W=$(mktemp -d); cd $W && colcon build --base-paths /workspace/IKA/ros2_ws/src --packages-select rover_perception >/tmp/b.log 2>&1;
   source install/setup.bash;
   (ros2 launch rover_perception detections.launch.py use_sim_time:=true model:=finetuned >/tmp/det.log 2>&1 &);
   ros2 launch rover_perception colorized_points.launch.py use_sim_time:=true >/tmp/col.log 2>&1' >/dev/null
sleep 25
# after 12 s facing the objects, turn in place at 0.3 rad/s for 10 s; rover_vehicle stops when commands end
docker exec -d "$SIM" bash -lc 'sleep 12; source /opt/ros/humble/setup.bash && timeout 10 ros2 topic pub -r 10 /cmd_vel geometry_msgs/msg/Twist "{angular: {z: 0.3}}"'
docker exec "$AI" bash -lc "source /opt/ros/humble/setup.bash && cd /tmp/tmp.* && source install/setup.bash && \
  python3 /workspace/IKA/ai/tools/export_ground_station_sample.py --seconds 25 --voxel-m 0.10 --out /workspace/IKA/$OUT"
echo "sample written to $OUT"
