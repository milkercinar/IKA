#!/usr/bin/env bash
# Stop what start_auto.sh started (each part in its own process group). Usage: stop_auto.sh RUNTIME_DIR
D="$1"
while read -r name pid; do kill -INT -- "-$pid" 2>/dev/null && echo "INT $name"; done < "$D/pids.txt"
sleep 8
while read -r name pid; do kill -KILL -- "-$pid" 2>/dev/null && echo "KILL $name"; done < "$D/pids.txt"
docker rm -f ika-mqtt-demo > /dev/null 2>&1; echo stopped
