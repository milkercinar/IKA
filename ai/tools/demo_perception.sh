#!/usr/bin/env bash
# One-command perception demo on İlker's laptop (host side, repository root):
#   bash ai/tools/demo_perception.sh start   # Gazebo GUI + test objects + RViz + detection/colorization + viewer
#   bash ai/tools/demo_perception.sh stop    # close everything
# Needs: .env profile, the local docker/docker-compose.override.yml with DISPLAY/X11 (and GPU) for
# the sim and ai services, built images ika-dev-sim / ika-dev-ai, ONNX models under ~/ika_data.
# The same steps by hand: people/mustafa_ilker_cinar/OGRENME_REHBERI.md, section "Gazebo'da görmek".
set -euo pipefail
cd "$(dirname "$0")/../.."
COMPOSE=(docker compose --env-file .env -f docker/docker-compose.yml -f docker/docker-compose.override.yml)
DATA="${IKA_DATA_ROOT:-$HOME/ika_data}"

case "${1:-}" in
start)
  xhost +si:localuser:"$(id -un)" >/dev/null
  echo "1/5 building the ROS workspace in the sim container (first time takes a minute)"
  "${COMPOSE[@]}" --profile sim run --rm -e ROVER_MODE=gazebo sim bash -lc \
    'source /opt/ros/humble/setup.bash && cd /workspace/IKA/ros2_ws && colcon build >/tmp/build.log 2>&1 || { tail -20 /tmp/build.log; exit 1; }'
  echo "2/5 starting Gazebo (GUI) with the rover"
  docker rm -f ika-demo-sim ika-demo-ai >/dev/null 2>&1 || true
  "${COMPOSE[@]}" --profile sim run -d --name ika-demo-sim -e ROVER_MODE=gazebo \
    -e IGN_FUEL_CACHE_PATH=/data/ika/fuel_cache -v "$DATA":/data/ika sim bash -lc \
    'source /opt/ros/humble/setup.bash && source /workspace/IKA/ros2_ws/install/setup.bash && ros2 launch rover_bringup sim.launch.py' >/dev/null
  sleep 40
  echo "3/5 adding test objects (person, backpack, red box) and opening RViz"
  docker exec ika-demo-sim bash -lc 'source /opt/ros/humble/setup.bash && bash /workspace/IKA/ai/tools/spawn_test_objects.sh &&
    (rviz2 -d /workspace/IKA/ros2_ws/src/rover_perception/rviz/perception_demo.rviz >/tmp/rviz.log 2>&1 &)'
  echo "4/5 starting detection + colorization nodes and the detection viewer"
  "${COMPOSE[@]}" --profile ai run -d --name ika-demo-ai -e ROVER_MODE=gazebo -e IKA_DATA_ROOT=/data/ika \
    -v "$DATA":/data/ika ai bash -lc 'source /opt/ros/humble/setup.bash; W=$(mktemp -d); cd $W &&
      colcon build --base-paths /workspace/IKA/ros2_ws/src --packages-select rover_perception >/tmp/b.log 2>&1;
      source install/setup.bash;
      (ros2 launch rover_perception detections.launch.py use_sim_time:=true >/tmp/det.log 2>&1 &);
      (ros2 launch rover_perception colorized_points.launch.py use_sim_time:=true >/tmp/col.log 2>&1 &);
      sleep 8; python3 /workspace/IKA/ai/tools/detection_viewer.py --sim-time' >/dev/null
  echo "5/5 done. Windows: Gazebo, RViz (colorized points), 'IKA detections'."
  echo "Drive the rover:  docker exec -it ika-demo-sim bash -lc 'source /opt/ros/humble/setup.bash && ros2 run teleop_twist_keyboard teleop_twist_keyboard'"
  echo "Stop everything:  bash ai/tools/demo_perception.sh stop"
  ;;
stop)
  docker stop ika-demo-ai ika-demo-sim >/dev/null 2>&1 || true
  docker rm ika-demo-ai ika-demo-sim >/dev/null 2>&1 || true
  echo "stopped"
  ;;
*)
  echo "usage: bash ai/tools/demo_perception.sh start|stop"; exit 2 ;;
esac
