#!/usr/bin/env bash
# Mission-battery stack (SIMULATION_ONLY): headless Gazebo plateau world + Nav2, telemetry gateway, MQTT broker,
# RViz, ground station backend. Same as ~/ika_r18_runs/auto1209/start_auto.sh (EXP_NAV_038/066/068 battery), paths
# derived from this checkout. Usage: start_auto.sh RUNTIME_DIR   (pids.txt and logs go there; stop with stop_auto.sh)
set -u
D="$1"; mkdir -p "$D"
H="$(cd "$(dirname "$0")" && pwd)"; WT="$(cd "$H/../.." && pwd)"
GSW="${GSW:-$WT}"   # ground station deps (backend .venv) - default this checkout
cd "$WT" || exit 1
set +u; source scripts/native_env.sh oguzhan > /dev/null 2>&1; set -u
: > "$D/pids.txt"
bg() { local name="$1"; shift; setsid nohup "$@" > "$D/$name.log" 2>&1 & echo "$name $!" >> "$D/pids.txt"; }
docker rm -f ika-mqtt-demo > /dev/null 2>&1
docker run --rm -d --name ika-mqtt-demo -p 127.0.0.1:1883:1883 eclipse-mosquitto:2.0.18 \
  mosquitto -c /mosquitto-no-auth.conf > /dev/null && echo "broker up"
W="$WT/ros2_ws/install/rover_simulation/share/rover_simulation/worlds/rough_terrain_textured.sdf"
bg sim ros2 launch rover_bringup sim.launch.py headless:=true navigation:=true \
  world:="$W" x:=-24.0 y:=-4.0 z:=1.5 yaw:=3.14159
for i in $(seq 1 60); do
  sleep 3
  timeout 5 ros2 topic echo --once --no-arr /sensors/lidar/points sensor_msgs/msg/PointCloud2 > /dev/null 2>&1 && break
done
echo "lidar after $((i * 3)) s"
export ROVER_MODE=gazebo MQTT_HOST=127.0.0.1 MQTT_PORT=1883 MQTT_USERNAME="" MQTT_PASSWORD=""
bg gateway ros2 launch rover_gateway telemetry.launch.py home_xy:=0,0
bg rviz /opt/ros/humble/bin/rviz2 -d "$H/auto.rviz" --ros-args -p use_sim_time:=true
cd "$GSW/ground_station/backend" || exit 1
PYTHONPATH="$WT/ground_station/backend/src" GS_HTTP_HOST=127.0.0.1 GS_HTTP_PORT=8000 \
  bg backend "$GSW/ground_station/backend/.venv/bin/python" -c "from gs_backend.main import run; run()"
echo started; cat "$D/pids.txt"
