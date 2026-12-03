#!/usr/bin/env bash
# One-command perception demo on İlker's laptop (host side, repository root):
#   bash ai/tools/demo_perception.sh start            # Gazebo GUI + test objects + RViz + detection/colorization + viewer
#   bash ai/tools/demo_perception.sh start zeroshot   # same, but the detector runs the old zero-shot model (comparison)
#   bash ai/tools/demo_perception.sh drive            # keyboard driving (run in its own terminal, after start)
#   bash ai/tools/demo_perception.sh stop             # close everything
# Needs: .env profile, the local docker/docker-compose.override.yml with DISPLAY/X11 (and GPU) for
# the sim and ai services, built images ika-dev-sim / ika-dev-ai, ONNX models under ~/ika_data
# (bash ai/tools/fetch_models.sh). Without the viewer window, the rover bringup alone also starts the
# nodes: sim.launch.py detections:=true colorized_points:=true (ai/models/README.md).
# The same steps by hand: people/mustafa_ilker_cinar/OGRENME_REHBERI.md, section "Gazebo'da görmek".
set -euo pipefail
cd "$(dirname "$0")/../.."
COMPOSE=(docker compose --env-file .env -f docker/docker-compose.yml -f docker/docker-compose.override.yml)
DATA="${IKA_DATA_ROOT:-$HOME/ika_data}"

case "${1:-}" in
start)
  MODEL="${2:-finetuned}"
  case "$MODEL" in finetuned|zeroshot) ;; *) echo "model must be finetuned or zeroshot"; exit 2 ;; esac
  xhost +si:localuser:"$(id -un)" >/dev/null
  echo "1/5 building the ROS workspace in the sim container (first time takes a minute)"
  # Build outside the repository (in the data root) so the checkout stays clean for the validators.
  "${COMPOSE[@]}" --profile sim run --rm -e ROVER_MODE=gazebo -v "$DATA":/data/ika sim bash -lc \
    'source /opt/ros/humble/setup.bash && colcon --log-base /data/ika/demo_ws/log build --base-paths /workspace/IKA/ros2_ws/src \
       --build-base /data/ika/demo_ws/build --install-base /data/ika/demo_ws/install >/tmp/build.log 2>&1 || { tail -20 /tmp/build.log; exit 1; }'
  echo "2/5 starting Gazebo (GUI) with the rover"
  docker rm -f ika-demo-sim ika-demo-ai >/dev/null 2>&1 || true
  "${COMPOSE[@]}" --profile sim run -d --name ika-demo-sim -e ROVER_MODE=gazebo \
    -e IGN_FUEL_CACHE_PATH=/data/ika/fuel_cache -v "$DATA":/data/ika sim bash -lc \
    'source /opt/ros/humble/setup.bash && source /data/ika/demo_ws/install/setup.bash && ros2 launch rover_bringup sim.launch.py' >/dev/null
  sleep 40
  echo "3/5 adding test objects (person, backpack, red box) and opening RViz"
  docker exec ika-demo-sim bash -lc 'source /opt/ros/humble/setup.bash && bash /workspace/IKA/ai/tools/spawn_test_objects.sh &&
    (rviz2 -d /workspace/IKA/ros2_ws/src/rover_perception/rviz/perception_demo.rviz >/tmp/rviz.log 2>&1 &)'
  echo "4/5 starting detection + colorization nodes and the detection viewer"
  "${COMPOSE[@]}" --profile ai run -d --name ika-demo-ai -e ROVER_MODE=gazebo -e IKA_DATA_ROOT=/data/ika \
    -e DEMO_MODEL="$MODEL" -v "$DATA":/data/ika ai bash -lc 'source /opt/ros/humble/setup.bash; W=$(mktemp -d); cd $W &&
      colcon build --base-paths /workspace/IKA/ros2_ws/src --packages-select rover_perception >/tmp/b.log 2>&1;
      source install/setup.bash;
      (ros2 launch rover_perception detections.launch.py use_sim_time:=true model:=$DEMO_MODEL >/tmp/det.log 2>&1 &);
      (ros2 launch rover_perception colorized_points.launch.py use_sim_time:=true >/tmp/col.log 2>&1 &);
      sleep 8; python3 /workspace/IKA/ai/tools/detection_viewer.py --sim-time' >/dev/null
  echo "5/5 done (detector model: $MODEL). Windows: Gazebo, RViz (colorized points), 'IKA detections'."
  echo "Drive the rover:  bash ai/tools/demo_perception.sh drive   (in a new terminal)"
  echo "Stop everything:  bash ai/tools/demo_perception.sh stop"
  ;;
drive)
  echo "Keys: i forward, , back, j/l turn in place, k stop, q/z faster/slower. HOLD the key (0.5 s watchdog). Ctrl+C to quit."
  docker exec -it ika-demo-sim bash -lc 'source /opt/ros/humble/setup.bash && ros2 run teleop_twist_keyboard teleop_twist_keyboard'
  ;;
stop)
  docker rm -f ika-demo-gs-frontend ika-demo-gs-backend ika-demo-mqtt >/dev/null 2>&1 || true   # demo_ground_station.sh
  docker stop ika-demo-ai ika-demo-sim >/dev/null 2>&1 || true
  docker rm ika-demo-ai ika-demo-sim >/dev/null 2>&1 || true
  echo "stopped"
  ;;
*)
  echo "usage: bash ai/tools/demo_perception.sh start [finetuned|zeroshot] | drive | stop"; exit 2 ;;
esac
