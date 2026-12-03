#!/usr/bin/env bash
# Source in every shell on a native Ubuntu 22.04 + Humble machine (ADR 2026-12-02):
#   source scripts/native_env.sh [profile]      # profile: oguzhan (default), ilker, baran, zeynep, integration
# Sets the same variables the containers get from compatibility/env/<profile>.env.example, with the
# CycloneDDS file taken from this checkout, then sources ROS and the workspace overlay if built.
_ika_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
_ika_profile="${1:-${ROVER_PROFILE:-oguzhan}}"
_ika_env="${_ika_root}/compatibility/env/${_ika_profile}.env.example"
if [[ ! -f "${_ika_env}" ]]; then
  echo "native_env: no profile ${_ika_env}" >&2
  return 1 2>/dev/null || exit 1
fi
while IFS='=' read -r _k _v; do
  [[ -z "${_k}" || "${_k}" == \#* ]] && continue
  case "${_k}" in
    ROS_DISTRO|RMW_IMPLEMENTATION|ROS_DOMAIN_ID|GZ_PARTITION|ROVER_PROFILE|ROVER_ID|ROVER_MODE|MQTT_HOST|MQTT_PORT|API_BIND_HOST|API_PORT)
      export "${_k}=${_v}" ;;
  esac
done < "${_ika_env}"
export IGN_PARTITION="${GZ_PARTITION}"           # Fortress reads IGN_PARTITION
export CYCLONEDDS_URI="file://${_ika_root}/compatibility/cyclonedds.xml"
# EXP_PERF_003 (2026-12-03): one OpenBLAS/OpenMP thread per process. numpy's OpenBLAS otherwise spins a
# thread per core around every small matrix product in the Python nodes (sim CPU -43 % / -59 %, same
# results). Same value as the ROS containers; an explicit value in the caller's shell is kept.
export OPENBLAS_NUM_THREADS="${OPENBLAS_NUM_THREADS:-1}" OMP_NUM_THREADS="${OMP_NUM_THREADS:-1}"
# Hybrid-graphics laptop: render Gazebo/RViz on the NVIDIA GPU (EXP_PERF_001).
export __NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia
source /opt/ros/humble/setup.bash
[[ -f "${_ika_root}/ros2_ws/install/setup.bash" ]] && source "${_ika_root}/ros2_ws/install/setup.bash"
echo "native_env: profile ${ROVER_PROFILE}, ROS_DOMAIN_ID ${ROS_DOMAIN_ID}, partition ${GZ_PARTITION}, workspace ${_ika_root}"
unset _ika_root _ika_profile _ika_env _k _v
