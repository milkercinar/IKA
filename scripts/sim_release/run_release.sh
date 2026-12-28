#!/usr/bin/env bash
# Release checklist runner (SIMULATION_ONLY). Same stages and commands as ~/ika_r18_runs/v11/run.sh (EXP_RELEASE_013),
# but runs on THIS checkout (no checkout inside) and writes to OUT_DIR. Criteria live in the pre-registered
# EXP_RELEASE_* record, not here.
# Usage: run_release.sh OUT_DIR [STAGES]   STAGES: any of 1 2 3 4 5 6 (default "1 2 3 4 5 6")
#   1 terrain x10 (slopes, mountain, rough, slippery, plain, mapping)   2 acceptance x1 (20 tests)
#   3 negative x10, survey_lidar x10, survey x2, grass, ditch x3, hazard_approach x5, ramp_over x2, nav_escape x2
#   4 GS backend acceptance   5 battery E x3 + ramp R (plateau world, GS API)   6 natural worlds (information only)
# Judge ditch with ditch_envelope.sh OUT/s3 (never by the test exit code); battery with eval_bat.py OUT.
set -u
export ROS_LOCALHOST_ONLY=1 IGN_IP=127.0.0.1 GZ_IP=127.0.0.1 LC_ALL=en_US.UTF-8 PATH="$HOME/.local/bin:$PATH"
R="$(mkdir -p "$1" && cd "$1" && pwd)"; STAGES="${2:-1 2 3 4 5 6}"
H="$(cd "$(dirname "$0")" && pwd)"; WP="$(cd "$H/../.." && pwd)"; A="$R/auto"
GSW="${GSW:-$WP}"
on() { case " $STAGES " in *" $1 "*) return 0;; esac; return 1; }
clean() {
  for p in $(ps -eo pid,cmd | grep -E "$WP/ros2_ws/install|/opt/ros/humble/lib|ign[ ]gazebo" | grep -v grep | awk '{print $1}'); do kill -KILL $p 2>/dev/null; done
  timeout 15 ros2 daemon stop > /dev/null 2>&1; sleep 3
}
if pgrep -u "$USER" -f "[i]gn gazebo|[g]z sim" > /dev/null; then echo "release: gazebo still running, abort"; exit 1; fi
timeout 15 ros2 daemon stop > /dev/null 2>&1
cd "$WP" || exit 1
(set +u; source /opt/ros/humble/setup.bash && cd ros2_ws && colcon build --symlink-install > $R/build.log 2>&1) || { echo "release: build failed"; exit 1; }
echo "release: built $(git rev-parse --short HEAD) stages [$STAGES] $(date +%T)"
git rev-parse HEAD > $R/commit.txt; git status --porcelain --untracked-files=no > $R/dirty.txt
set +u; source scripts/native_env.sh oguzhan >/dev/null 2>&1; set -u
export IKA_SIM_NATIVE=1 IKA_CANDIDATE_COMMIT="$(git rev-parse --short HEAD)"
if on 1 || on 2 || on 3; then setsid bash $H/outage_harness.sh > $R/outage.log 2>&1 < /dev/null & HARNESS=$!; fi
if on 1; then
  echo "release: stage1 $(date +%T)"
  IKA_REPEAT_DIR=$R/s1 bash scripts/run_sim_repeats.sh test_sim_terrain_slopes:10 test_sim_terrain_mountain:10 \
    test_sim_terrain_rough:10 test_sim_terrain_slippery:10 test_sim_terrain_plain:10 test_sim_mapping:10 > $R/s1.out 2>&1
  echo "release: stage1 $(cut -f1,3 $R/s1/runs.tsv | sort | uniq -c | tr -s ' ' | tr '\n' ';') $(date +%T)"
fi
if on 2; then
  echo "release: stage2 $(date +%T)"
  IKA_REPEAT_DIR=$R/s2 bash scripts/run_sim_repeats.sh test_sim_smoke:1 test_sim_sensors:1 test_sim_drive:1 \
    test_sim_localization:1 test_sim_mapping:1 test_freshness_interlock:1 test_sim_navigation:1 \
    test_sim_colorized_points:1 test_sim_detections:1 \
    test_sim_survey:1 test_sim_survey_faults:1 test_sim_survey_localization:1 test_sim_survey_lidar:1 \
    test_sim_survey_detector_silence:1 test_sim_survey_battery:1 test_sim_hazard:1 \
    test_sim_gateway_survey:1 test_sim_gateway_stop:1 test_sim_gateway_detections:1 test_sim_gateway_reconnect:1 > $R/s2.out 2>&1
  echo "release: stage2 $(cut -f1,3 $R/s2/runs.tsv | tr '\t\n' ': ') $(date +%T)"
fi
if on 3; then
  echo "release: stage3 $(date +%T)"
  IKA_REPEAT_DIR=$R/s3 bash scripts/run_sim_repeats.sh test_sim_terrain_negative:10 test_sim_survey_lidar:10 \
    test_sim_survey:2 test_sim_terrain_grass:1 test_sim_terrain_ditch:3 test_sim_terrain_hazard_approach:5 \
    test_sim_ramp_over:2 test_sim_nav_escape:2 > $R/s3.out 2>&1
  echo "release: stage3 $(cut -f1,3 $R/s3/runs.tsv | sort | uniq -c | tr -s ' ' | tr '\n' ';') $(date +%T)"
  echo "release: ditch $(bash $H/ditch_envelope.sh $R/s3 | awk '{print $NF}' | tr '\n' ' ')"
fi
[ -n "${HARNESS:-}" ] && { kill -TERM -- -$HARNESS 2>/dev/null; kill $HARNESS 2>/dev/null; }
if on 4; then
  echo "release: stage4 GS backend $(date +%T)"
  docker rm -f ika-mqtt-repeat >/dev/null 2>&1
  docker run --rm -d --name ika-mqtt-repeat -p 127.0.0.1:1883:1883 eclipse-mosquitto:2.0.18 mosquitto -c /mosquitto-no-auth.conf >/dev/null
  GS_BACKEND_SITE=$GSW/ground_station/backend/.venv/lib/python3.10/site-packages IKA_ACCEPTANCE_DIR=$R/s4 \
    bash scripts/run_sim_acceptance.sh test_sim_ground_station_backend > $R/s4.out 2>&1
  echo "release: stage4 $(grep -o 'test_sim_ground_station_backend: [A-Z_]*' $R/s4.out | tail -1) $(date +%T)"
  docker rm -f ika-mqtt-repeat >/dev/null 2>&1
fi
clean
if on 5; then
  up() { for i in $(seq 1 60); do timeout 5 ros2 param get /rover_gateway_telemetry use_sim_time --no-daemon > /dev/null 2>&1 && break; sleep 3; done; }
  for r in c1 c2 c3; do
    GSW=$GSW bash $H/start_auto.sh $A > $R/start_$r.log 2>&1
    up; echo "release: battery $r stack up $(date +%T)"; sleep 60
    cd $A
    setsid timeout 3700 python3 $H/drift_log3.py $R/drift3_$r.txt > /dev/null 2>&1 < /dev/null &
    LOGGER=$!
    T0=$(date +%s)
    timeout 3600 python3 -u $H/battery.py $R/bat_$r > $R/bat_$r.log 2>&1
    echo "$T0 $(date +%s)" > $R/win_$r.txt
    OOM=$(journalctl -k --since "@$T0" 2>/dev/null | grep -c "Out of memory: Killed process")
    [ "$OOM" -gt 0 ] && echo "release: OOM kill during battery $r $(date +%T)"
    kill -TERM -- -$LOGGER 2>/dev/null; kill $LOGGER 2>/dev/null
    cd $WP
    echo "release: battery $r $(grep -c '"state": "completed"' $R/bat_$r.log) completed, home: $(grep 'home:' $R/bat_$r.log | cut -c1-60) $(date +%T)"
    bash $H/stop_auto.sh $A > /dev/null 2>&1; cp $A/sim.log $R/sim_$r.log 2>/dev/null; cp $A/gateway.log $R/gateway_$r.log 2>/dev/null
    clean
  done
  python3 $H/eval_bat.py $R > $R/eval_bat.txt 2>&1; echo "release: E $(tail -1 $R/eval_bat.txt) $(date +%T)"
  GSW=$GSW bash $H/start_auto.sh $A > $R/start_ramp.log 2>&1
  up; sleep 60; cd $A
  timeout 3000 python3 -u $H/ramp.py $R/ramp > $R/ramp.log 2>&1
  cd $WP
  echo "release: ramp $(grep -c '"state": "completed"' $R/ramp.log) completed, home: $(grep 'home:' $R/ramp.log | cut -c1-60) $(date +%T)"
  bash $H/stop_auto.sh $A > /dev/null 2>&1; cp $A/sim.log $R/sim_ramp.log 2>/dev/null; clean
fi
if on 6; then
  set +u; source scripts/native_env.sh oguzhan >/dev/null 2>&1; set -u
  for T in hills mountain rocky gullies; do
    D=$R/nat_$T; IKA_NAT_TERRAIN=$T IKA_REPEAT_DIR=$D bash scripts/run_sim_repeats.sh test_sim_terrain_natural:1 > $D.out 2>&1
    echo "release: natural $T $(cut -f3,4 $D/runs.tsv | tr '\t' ' ') $(date +%T)"
  done
fi
echo "release: ALL_DONE $(date +%T)"
