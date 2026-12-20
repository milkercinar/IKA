#!/usr/bin/env bash
# Add the Ground Station to a running perception demo (ai/tools/demo_perception.sh start), host side:
#   bash ai/tools/demo_ground_station.sh start   # broker + Gateway (R11 detections) + gs_backend + frontend
#   bash ai/tools/demo_ground_station.sh stop
# Everything joins the network of the demo's simulation container (ika-demo-sim), which is the host network
# since the ROS services use network_mode: host; the browser opens the printed address (127.0.0.1). Node and uv run in containers
# (node:22-slim, python:3.10-slim), nothing is installed on the host. The Ground Station code is
# Zeynep's (ground_station/); this script only starts it, read-only from the checkout.
set -uo pipefail
cd "$(dirname "$0")/../.."
SIM=ika-demo-sim; BROKER=ika-demo-mqtt; GS=ika-demo-gs-backend; FE=ika-demo-gs-frontend
case "${1:-}" in
start)
  docker inspect -f '{{.State.Running}}' "$SIM" 2>/dev/null | grep -q true \
    || { echo "$SIM is not running: start the demo first (bash ai/tools/demo_perception.sh start)"; exit 1; }
  docker rm -f "$FE" "$GS" "$BROKER" >/dev/null 2>&1
  echo "1/4 MQTT broker"
  docker run -d --rm --name "$BROKER" --network "container:$SIM" eclipse-mosquitto:2.0.18 mosquitto -c /mosquitto-no-auth.conf >/dev/null
  echo "2/4 Gateway (detections:=true)"
  docker exec -d "$SIM" bash -lc 'source /opt/ros/humble/setup.bash && source /data/ika/demo_ws/install/setup.bash && ros2 launch rover_gateway telemetry.launch.py detections:=true > /tmp/gateway.log 2>&1'
  echo "3/4 Ground Station backend (first time downloads Python packages)"
  docker run -d --rm --name "$GS" --network "container:$SIM" -v "$PWD":/repo:ro -e UV_CACHE_DIR=/tmp/uvc python:3.10-slim bash -c \
    'pip install -q uv==0.5.11 >/dev/null 2>&1; cp -r /repo /tmp/IKA; cd /tmp/IKA/ground_station/backend && uv run --locked gs-backend > /tmp/gs.log 2>&1' >/dev/null
  echo "4/4 Ground Station frontend (first time downloads npm packages)"
  docker run -d --rm --name "$FE" --network "container:$SIM" -v "$PWD/ground_station/frontend":/src:ro node:22-slim bash -c \
    'cp -r /src /tmp/fe && cd /tmp/fe && rm -rf node_modules && npm ci --no-audit --no-fund > /tmp/npm.log 2>&1 && npm run dev -- --host 0.0.0.0 > /tmp/vite.log 2>&1' >/dev/null
  IP=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' "$SIM")
  [ -n "$IP" ] || IP=127.0.0.1   # host network (docker-compose.yml network_mode: host): the frontend is on this machine
  for _ in $(seq 1 100); do   # up to 5 min (first npm/uv download, loaded CPU)
    curl -s -o /dev/null "http://$IP:5173/api/health" 2>/dev/null && curl -s "http://$IP:5173/api/health" | grep -q '"status":"ok"' && break
    sleep 3
  done
  if curl -s "http://$IP:5173/api/health" | grep -q '"status":"ok"'; then
    echo "Ground Station: open http://$IP:5173 in your browser (panel 'Kamera tespitleri' on the right)"
  else
    echo "Ground Station did not come up yet; logs: docker exec $FE tail /tmp/vite.log ; docker exec $GS tail /tmp/gs.log"
  fi
  ;;
stop)
  docker rm -f "$FE" "$GS" "$BROKER" >/dev/null 2>&1
  docker exec "$SIM" bash -lc 'pkill -f telemetry_gateway' >/dev/null 2>&1
  echo "stopped (the demo itself keeps running; bash ai/tools/demo_perception.sh stop closes it)"
  ;;
*)
  echo "usage: bash ai/tools/demo_ground_station.sh start | stop"; exit 2 ;;
esac
