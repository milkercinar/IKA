#!/usr/bin/env bash
# W08 detection-path measurement in a headless simulation (host side, repository root):
#   bash ai/tools/run_detection_path_check.sh NAME [CMD_VEL_TWIST]
# Starts sim.launch.py headless:=true detections:=true (+ $SIM_ARGS), a local MQTT broker in the sim
# container's network, the test objects, the bridge, and measure_detection_path.py for 60 s.
# Output: $IKA_DATA_ROOT/experiments/W08_detection_path/<NAME>.json (+ _raw.json).
#   BRIDGE=gateway             the real Gateway: rover_gateway telemetry.launch.py detections:=true (R11, c920a0e)
#   BRIDGE=stand-in (default)  ai/tools/stand_in_detection_bridge.py: TEST STAND-IN, not the Gateway.
#   BRIDGE=none                something else publishes perception/detections.
# Example: bash ai/tools/run_detection_path_check.sh turning "{linear: {x: 0.15}, angular: {z: 0.4}}"
set -uo pipefail
cd "$(dirname "$0")/../.."
NAME="${1:?name}"; DRIVE="${2:-}"; BRIDGE="${BRIDGE:-stand-in}"; SIM_ARGS="${SIM_ARGS:-}"
COMPOSE=(docker compose --env-file .env -f docker/docker-compose.yml -f docker/docker-compose.override.yml)
DATA="${IKA_DATA_ROOT:-$HOME/ika_data}"; SIM=ika-path-sim; BROKER=ika-path-mqtt
OUT=/data/ika/experiments/W08_detection_path
POLICY=newest; [ "$BRIDGE" = stand-in ] && POLICY=fifo   # stand-in forwards every list; the Gateway sends the newest
cleanup() { docker rm -f "$BROKER" "$SIM" >/dev/null 2>&1; }
trap cleanup EXIT; cleanup
"${COMPOSE[@]}" --profile sim run --rm -e ROVER_MODE=gazebo -v "$DATA":/data/ika sim bash -lc \
  'source /opt/ros/humble/setup.bash && colcon --log-base /data/ika/demo_ws/log build --base-paths /workspace/IKA/ros2_ws/src \
     --build-base /data/ika/demo_ws/build --install-base /data/ika/demo_ws/install >/tmp/b.log 2>&1 || { tail -20 /tmp/b.log; exit 1; }' || exit 1
"${COMPOSE[@]}" --profile sim run -d --name "$SIM" -e ROVER_MODE=gazebo -e IKA_DATA_ROOT=/data/ika \
  -e IGN_FUEL_CACHE_PATH=/data/ika/fuel_cache -v "$DATA":/data/ika sim bash -lc \
  "source /opt/ros/humble/setup.bash && source /data/ika/demo_ws/install/setup.bash && ros2 launch rover_bringup sim.launch.py headless:=true detections:=true $SIM_ARGS > /tmp/sim.log 2>&1" >/dev/null
docker run -d --rm --name "$BROKER" --network "container:$SIM" eclipse-mosquitto:2.0.18 mosquitto -c /mosquitto-no-auth.conf >/dev/null
sleep 45
docker exec "$SIM" bash -lc 'source /opt/ros/humble/setup.bash && bash /workspace/IKA/ai/tools/spawn_test_objects.sh'
if [ "$BRIDGE" = gateway ]; then
  docker exec -d "$SIM" bash -lc 'source /opt/ros/humble/setup.bash && source /data/ika/demo_ws/install/setup.bash && ros2 launch rover_gateway telemetry.launch.py detections:=true > /tmp/gateway.log 2>&1'
elif [ "$BRIDGE" = stand-in ]; then
  docker exec -d "$SIM" bash -lc 'source /opt/ros/humble/setup.bash && source /data/ika/demo_ws/install/setup.bash && python3 /workspace/IKA/ai/tools/stand_in_detection_bridge.py > /tmp/bridge.log 2>&1'
fi
sleep 15
if [ -n "$DRIVE" ]; then
  docker exec -d "$SIM" bash -lc "source /opt/ros/humble/setup.bash && timeout 75 ros2 topic pub -r 20 /cmd_vel geometry_msgs/msg/Twist '$DRIVE' >/dev/null"
fi
docker exec "$SIM" bash -lc "source /opt/ros/humble/setup.bash && source /data/ika/demo_ws/install/setup.bash && \
  python3 /workspace/IKA/ai/tools/measure_detection_path.py --duration-s 60 --policy $POLICY --out $OUT/$NAME.json --raw $OUT/${NAME}_raw.json"
