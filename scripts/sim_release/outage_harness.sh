#!/usr/bin/env bash
# Broker outage harness (EXP_RELEASE_005) for test_sim_gateway_reconnect (native). The repeat runner's broker
# is a --rm container, so "back" = a fresh one without retained messages (as after a broker restart).
REQ=/tmp/ika_broker_outage.request; DONE=/tmp/ika_broker_outage.done
rm -f "$REQ" "$DONE"
while true; do
  if [[ -e "$REQ" ]]; then
    rm -f "$REQ" "$DONE"
    echo "outage start $(date +%T)"
    docker rm -f ika-mqtt-repeat >/dev/null 2>&1
    sleep 20
    docker run --rm -d --name ika-mqtt-repeat -p 127.0.0.1:1883:1883 eclipse-mosquitto:2.0.18 \
      mosquitto -c /mosquitto-no-auth.conf >/dev/null
    touch "$DONE"
    echo "outage done $(date +%T)"
  fi
  sleep 0.5
done
