#!/usr/bin/env bash
# Run the Gazebo scenario acceptance tests one after another and write a summary
# (sim-v0.1 release checklist, docs/11_testing/SIM_V0_1_RELEASE_CHECKLIST.md).
#
# Run INSIDE the sim container (Jammy/Humble/Fortress) after
#   cd ros2_ws && colcon build --symlink-install
# Usage: [IKA_CANDIDATE_COMMIT=<sha>] bash scripts/run_sim_acceptance.sh [suite|test ...]
#   suites: smoke survey gateway terrain robust all (default: all; robust is not in all)
#   tests:  any rover_bringup/test/test_sim_*.py name, e.g. test_sim_hazard
#
# One Gazebo simulation at a time: the script refuses to start a test while
# another Gazebo server runs in this container. The gateway suite needs an MQTT
# broker at MQTT_HOST:MQTT_PORT (test_sim_gateway_survey.py docstring); without
# one those tests are reported NOT_RUN. test_sim_gateway_reconnect.py (host-side
# outage harness) and test_sim_ground_station_backend.py (backend dependencies in
# GS_BACKEND_SITE) need the broker as well and are never part of a suite; run them
# by name (see the checklist).
# Simulation evidence only: no detector-performance, safety or clearance claim.
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WS="$ROOT/ros2_ws"
OUT="${IKA_ACCEPTANCE_DIR:-$HOME/.ros/ika_acceptance}/$(date -u +%Y%m%dT%H%M%SZ)"
# EXP_NET_002: Gazebo transport (ign-transport, also the gz -> ROS bridge) binds to the host's network
# interface by default. A wired link loss (2026-12-15 10:46-10:54, EXP_RELEASE_008 negative runs 4-5)
# stopped the simulated LiDAR reaching ROS ("Network is unreachable"), GLIM went silent for 115 s and the
# localization error reached 1.0 m. The simulation runs on one machine: keep its transport on loopback,
# as ROS_LOCALHOST_ONLY does for DDS. An IGN_IP / GZ_IP already set by the caller is kept.
export IGN_IP="${IGN_IP:-127.0.0.1}"
export GZ_IP="${GZ_IP:-${IGN_IP}}"

SMOKE=(test_sim_smoke test_sim_sensors test_sim_drive test_sim_localization test_sim_mapping
       test_freshness_interlock test_sim_navigation test_sim_colorized_points test_sim_detections)
SURVEY=(test_sim_survey test_sim_survey_faults test_sim_survey_localization test_sim_survey_lidar
        test_sim_survey_detector_silence test_sim_survey_battery test_sim_hazard)
GATEWAY=(test_sim_gateway_survey test_sim_gateway_stop test_sim_gateway_detections)
TERRAIN=(test_sim_terrain_negative test_sim_terrain_slopes test_sim_terrain_mountain)   # R16 rough-terrain world (EXP_TERRAIN_002/003/004)
ROBUST=(test_sim_terrain_plain test_sim_terrain_rough test_sim_terrain_grass test_sim_terrain_slippery)   # R18 robustness courses (EXP_ROBUST_*); not part of `all` until accepted
VEGETATION=(test_sim_terrain_tall_grass)   # V2 tall grass + hidden stakes (EXP_VEG_001); exploratory, not part of `all`
# Need the broker too but are never part of a suite (extra set-up, see their docstrings).
BROKER_EXTRA=(test_sim_gateway_reconnect test_sim_ground_station_backend)

declare -A TIMEOUT=(
  [test_sim_smoke]=180 [test_sim_sensors]=240 [test_sim_drive]=300 [test_sim_localization]=300
  [test_sim_mapping]=420 [test_freshness_interlock]=120 [test_sim_navigation]=900
  [test_sim_colorized_points]=900 [test_sim_detections]=300 [test_sim_survey]=7800 [test_sim_survey_faults]=3600
  [test_sim_survey_localization]=3600 [test_sim_survey_lidar]=3600
  [test_sim_survey_detector_silence]=3600 [test_sim_survey_battery]=3600 [test_sim_hazard]=3600
  [test_sim_gateway_survey]=3600 [test_sim_gateway_stop]=2400 [test_sim_gateway_detections]=900 [test_sim_terrain_negative]=4800 [test_sim_terrain_hazard_approach]=4800 [test_sim_terrain_slopes]=4800 [test_sim_terrain_mountain]=4800 [test_sim_terrain_natural]=7200
  [test_sim_terrain_plain]=2400 [test_sim_terrain_rough]=2400 [test_sim_terrain_grass]=2400 [test_sim_terrain_slippery]=2400 [test_sim_terrain_tall_grass]=2400
  [test_sim_gateway_reconnect]=3600 [test_sim_ground_station_backend]=3600
  [test_sim_lidar_outage_long]=2400
)

tests=()
for arg in "${@:-all}"; do
  case "$arg" in
    smoke) tests+=("${SMOKE[@]}") ;;
    survey) tests+=("${SURVEY[@]}") ;;
    gateway) tests+=("${GATEWAY[@]}") ;;
    terrain) tests+=("${TERRAIN[@]}") ;;
    robust) tests+=("${ROBUST[@]}") ;;
    vegetation) tests+=("${VEGETATION[@]}") ;;
    all) tests+=("${SMOKE[@]}" "${SURVEY[@]}" "${GATEWAY[@]}" "${TERRAIN[@]}") ;;
    test_*) tests+=("${arg%.py}") ;;
    *) echo "unknown suite or test: $arg" >&2; exit 2 ;;
  esac
done

if [[ ! -f "$WS/install/setup.bash" ]]; then
  echo "no $WS/install/setup.bash: build the workspace in the sim container first" >&2
  exit 2
fi
# colcon/ROS setup scripts read unset variables (COLCON_TRACE, AMENT_TRACE_*):
# source them without nounset.
set +u
# shellcheck disable=SC1091
source "$WS/install/setup.bash"
set -u
command -v launch_test >/dev/null || { echo "launch_test not found (sim container?)" >&2; exit 2; }

gazebo_running() { pgrep -f "ign gazebo|gz sim" >/dev/null; }
broker_up() {
  python3 - "${MQTT_HOST:-127.0.0.1}" "${MQTT_PORT:-1883}" <<'PY'
import socket, sys
try:
    socket.create_connection((sys.argv[1], int(sys.argv[2])), timeout=2.0).close()
except OSError:
    sys.exit(1)
PY
}

mkdir -p "$OUT"
# A copied tree (tar sync into the container) may carry no or a stale .git:
# then name the candidate explicitly with IKA_CANDIDATE_COMMIT=<sha>.
if [[ -n "${IKA_CANDIDATE_COMMIT:-}" ]]; then
  commit="$IKA_CANDIDATE_COMMIT (IKA_CANDIDATE_COMMIT, copied tree)"; dirty=""
else
  commit="$(git -C "$ROOT" rev-parse --short HEAD 2>/dev/null || echo "unknown (no git checkout)")"
  dirty="$(git -C "$ROOT" status --porcelain 2>/dev/null | head -1)"
fi
{
  echo "# Gazebo acceptance run $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo
  echo "- Commit: $commit${dirty:+ (dirty worktree)}"
  echo "- Workspace: $WS"
  echo "- Tests: ${tests[*]}"
  echo
  echo "| Test | Result | Wall s | Log |"
  echo "|---|---|---|---|"
} > "$OUT/summary.md"

failed=0
for t in "${tests[@]}"; do
  file="$WS/src/rover_bringup/test/$t.py"
  log="$OUT/$t.log"
  if [[ ! -f "$file" ]]; then
    result="MISSING"; secs=0
  elif [[ " ${GATEWAY[*]} ${BROKER_EXTRA[*]} " == *" $t "* ]] && ! broker_up; then
    result="NOT_RUN (no MQTT broker at ${MQTT_HOST:-127.0.0.1}:${MQTT_PORT:-1883})"; secs=0
  elif gazebo_running; then
    result="NOT_RUN (another Gazebo server is running)"; secs=0
  else
    echo "== $t $(date +%H:%M:%S)"
    start=$(date +%s)
    (cd "$WS" && timeout "${TIMEOUT[$t]:-3600}" launch_test "$file") > "$log" 2>&1
    code=$?
    secs=$(( $(date +%s) - start ))
    if [[ $code -eq 0 ]]; then result="PASSED"; else result="FAILED (exit $code)"; fi
    grep -E "^(EXP_|r13-)|^Ran |^OK|FAILED|AssertionError" "$log" | cut -c1-400 | tail -12
  fi
  [[ "$result" == PASSED ]] || failed=1
  echo "$t: $result"
  echo "| \`$t\` | $result | $secs | \`$(basename "$log")\` |" >> "$OUT/summary.md"
done

{
  echo
  echo "Key lines (EXP_ prints) per test:"
  echo
  for t in "${tests[@]}"; do
    [[ -f "$OUT/$t.log" ]] || continue
    echo "## $t"
    echo
    echo '```text'
    grep -E "^(EXP_|r13-)" "$OUT/$t.log" | cut -c1-600
    echo '```'
    echo
  done
} >> "$OUT/summary.md"

echo "summary: $OUT/summary.md"
exit $failed
