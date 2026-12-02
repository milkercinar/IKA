#!/usr/bin/env bash
# Repeat Gazebo acceptance tests N times each and keep every log (MVP R18.1, robustness campaign,
# docs/11_testing/ROBUSTNESS_AND_REALISTIC_GROUND.md). Run on the HOST (needs docker).
#
# Usage: IKA_CANDIDATE_COMMIT=<sha> bash scripts/run_sim_repeats.sh <test>:<count> [<test>:<count> ...]
#   e.g. IKA_CANDIDATE_COMMIT=f4dfe9f bash scripts/run_sim_repeats.sh test_sim_terrain_mountain:10 test_sim_mapping:10
# Env:
#   IKA_SIM_CONTAINER  sim container with the built workspace in /tmp/IKA (default ika-r8)
#                      give it the GPU (--gpus all, NVIDIA_DRIVER_CAPABILITIES=all): without it the sensors
#                      render on the CPU, 1.4-2.9x slower (EXP_PERF_001); record which one a run used
#   IKA_REPEAT_DIR     host directory for the logs (default $HOME/ika_r18_runs/<UTC stamp>)
#   IKA_SIM_NATIVE=1   native Ubuntu 22.04 + Humble (ADR 2026-12-02): runs in this checkout after
#                      `source scripts/native_env.sh` and a colcon build; no container; leftover ROS/Gazebo
#                      processes of this user are killed before every run instead of a container restart,
#                      gateway tests get a broker container on 127.0.0.1:1883
#   IKA_GLIM_*         passed into the container (A/B switches of lio_mapping.launch.py, e.g.
#                      IKA_GLIM_DEGENERACY_MIN=0, IKA_GLIM_SELF_FILTER=0); recorded in runs.tsv.header
#
# Every run starts from a freshly restarted container: leftover processes of the previous run made
# CycloneDDS fail at start-up ("rmw_create_node: failed to create domain", EXP_RELEASE_004). Gateway
# tests get a throw-away broker in the container's network. One Gazebo at a time: do not run anything
# else in the container meanwhile. Report: python3 scripts/sim_repeat_report.py <IKA_REPEAT_DIR>.
# Simulation evidence only: no detector-performance, safety or clearance claim.
set -uo pipefail

CONTAINER="${IKA_SIM_CONTAINER:-ika-r8}"
CANDIDATE="${IKA_CANDIDATE_COMMIT:-unknown}"
OUT="${IKA_REPEAT_DIR:-$HOME/ika_r18_runs/$(date -u +%Y%m%dT%H%M%SZ)}"
BROKER="ika-mqtt-repeat"

[[ $# -ge 1 ]] || { sed -n '2,8p' "$0"; exit 2; }
for spec in "$@"; do
  [[ "$spec" =~ ^test_[a-z0-9_]+:[0-9]+$ ]] || { echo "bad spec '$spec' (want test_name:count)" >&2; exit 2; }
done
mkdir -p "$OUT"
PASS_ENV=()
for name in $(compgen -e | grep -E '^IKA_GLIM_' | sort); do PASS_ENV+=(-e "$name=${!name}"); done
NATIVE="${IKA_SIM_NATIVE:-0}"
if [[ "$NATIVE" == "1" ]]; then
  ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
  command -v launch_test >/dev/null || { echo "native: source scripts/native_env.sh first" >&2; exit 2; }
  CONTAINER="native:$(hostname)"
fi
echo "candidate $CANDIDATE container $CONTAINER env ${PASS_ENV[*]:-none}" > "$OUT/runs.tsv.header"
echo "logs: $OUT"

for spec in "$@"; do
  test="${spec%%:*}"; count="${spec##*:}"
  mkdir -p "$OUT/$test"
  for i in $(seq 1 "$count"); do
    if [[ "$NATIVE" == "1" ]]; then
      # The container restart's job: no process of the previous run may survive (CycloneDDS start-up).
      pkill -INT -u "$USER" -f "ros2 launch|launch_test|ign gazebo|_ros2_daemon" 2>/dev/null; sleep 5
      pkill -KILL -u "$USER" -f "ign gazebo|/opt/ros/humble/lib/|$ROOT/ros2_ws/install/" 2>/dev/null; sleep 1
      docker rm -f "$BROKER" >/dev/null 2>&1
      if [[ "$test" == test_sim_gateway_* ]]; then
        docker run --rm -d --name "$BROKER" -p 127.0.0.1:1883:1883 eclipse-mosquitto:2.0.18 \
          mosquitto -c /mosquitto-no-auth.conf >/dev/null
      fi
      start=$(date +%s)
      dir="$HOME/.ros/ika_repeats/$test/$i"
      line=$(cd "$ROOT" && env IKA_CANDIDATE_COMMIT="$CANDIDATE" IKA_ACCEPTANCE_DIR="$dir" \
        bash scripts/run_sim_acceptance.sh "$test" 2>&1 | grep -E "^$test: " | tail -1)
      wall=$(( $(date +%s) - start ))
      result="${line#*: }"; result="${result:-NO_RESULT}"
      src=$(ls -td "$dir"/*/ 2>/dev/null | head -1)
      [[ -n "$src" ]] && cp "${src}${test}.log" "$OUT/$test/$i.log" 2>/dev/null
      printf '%s\t%s\t%s\t%s\t%s\n' "$test" "$i" "$result" "$wall" "$(date +%H:%M)" | tee -a "$OUT/runs.tsv"
      continue
    fi
    docker rm -f "$BROKER" >/dev/null 2>&1
    docker restart "$CONTAINER" >/dev/null || { echo "cannot restart $CONTAINER" >&2; exit 1; }
    if [[ "$test" == test_sim_gateway_* ]]; then
      docker run --rm -d --name "$BROKER" --network "container:$CONTAINER" eclipse-mosquitto:2.0.18 \
        mosquitto -c /mosquitto-no-auth.conf >/dev/null
    fi
    sleep 3
    start=$(date +%s)
    line=$(docker exec "${PASS_ENV[@]}" "$CONTAINER" bash -c "cd /tmp/IKA && IKA_CANDIDATE_COMMIT=$CANDIDATE \
      IKA_ACCEPTANCE_DIR=/tmp/ika_repeats/$test/$i bash scripts/run_sim_acceptance.sh $test 2>&1 \
      | grep -E '^$test: '" | tail -1)
    wall=$(( $(date +%s) - start ))
    result="${line#*: }"; result="${result:-NO_RESULT}"
    src=$(docker exec "$CONTAINER" bash -c "ls -td /tmp/ika_repeats/$test/$i/*/ 2>/dev/null | head -1")
    [[ -n "$src" ]] && docker cp "$CONTAINER:${src}${test}.log" "$OUT/$test/$i.log" >/dev/null 2>&1
    printf '%s\t%s\t%s\t%s\t%s\n' "$test" "$i" "$result" "$wall" "$(date +%H:%M)" | tee -a "$OUT/runs.tsv"
  done
done
docker rm -f "$BROKER" >/dev/null 2>&1
echo "done $(date +%H:%M); report: python3 scripts/sim_repeat_report.py $OUT"
