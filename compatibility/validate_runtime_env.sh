#!/usr/bin/env bash
set -euo pipefail

env_file="${1:-.env}"

if [[ ! -f "${env_file}" ]]; then
  echo "Missing ${env_file}. Copy compatibility/env/<person>.env.example to .env." >&2
  exit 1
fi

read_value() {
  local key="$1"
  awk -F= -v wanted="${key}" '$1 == wanted {sub(/^[^=]*=/, ""); print; exit}' "${env_file}"
}

profile="$(read_value ROVER_PROFILE)"
domain="$(read_value ROS_DOMAIN_ID)"
partition="$(read_value GZ_PARTITION)"
rover_id="$(read_value ROVER_ID)"

case "${profile}" in
  oguzhan) expected="41|ika_oguzhan|ika-dev-oguzhan" ;;
  ilker) expected="42|ika_ilker|ika-dev-ilker" ;;
  baran) expected="43|ika_baran|ika-dev-baran" ;;
  zeynep) expected="44|ika_zeynep|ika-dev-zeynep" ;;
  muhammed_ali) expected="45|ika_muhammed_ali|ika-dev-muhammed-ali" ;;
  integration) expected="49|ika_integration|ika-sim-integration" ;;
  *)
    echo "Invalid or missing ROVER_PROFILE in ${env_file}; choose a file from compatibility/env/." >&2
    exit 1
    ;;
esac

actual="${domain}|${partition}|${rover_id}"
if [[ "${actual}" != "${expected}" ]]; then
  echo "Runtime identity tuple does not match profile ${profile}. Copy its template again; do not edit one identity field alone." >&2
  exit 1
fi

echo "Runtime profile ${profile} validated: domain=${domain}, partition=${partition}, rover_id=${rover_id}"
