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
echo "candidate $CANDIDATE container $CONTAINER env ${PASS_ENV[*]:-none}" > "$OUT/runs.tsv.header"
echo "logs: $OUT"

for spec in "$@"; do
  test="${spec%%:*}"; count="${spec##*:}"
  mkdir -p "$OUT/$test"
  for i in $(seq 1 "$count"); do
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
