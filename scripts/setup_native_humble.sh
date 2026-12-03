#!/usr/bin/env bash
# Native ROS 2 Humble + Gazebo Fortress + GLIM on Ubuntu 22.04 (ADR 2026-12-02), the same stack as
# docker/Dockerfile.sim. Run once on a fresh 22.04 machine from the repository root:
#   bash scripts/setup_native_humble.sh
# then in every shell: source scripts/native_env.sh
# Idempotent: re-running skips finished steps. Reports drift from compatibility/native_humble_versions.yaml.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DART_TAG=v6.13.2
IGN_PHYSICS_VERSION=5.4.0
GLIM_VERSION=1.2.2
ONNXRUNTIME_VERSION=1.23.2
step() { printf '\n== %s\n' "$*"; }
# Parallel compile jobs bounded by memory (~2.5 GB per DART translation unit): with nproc on a 16-thread,
# 15 GB laptop without swap the DART build ran out of memory and took the NVIDIA driver down (EXP_PLATFORM_001).
JOBS=$(( $(awk '/MemTotal/ {print int($2/1024/1024)}' /proc/meminfo) * 2 / 5 ))
(( JOBS < 1 )) && JOBS=1
(( JOBS > $(nproc) )) && JOBS=$(nproc)

step "0. checks"
. /etc/os-release
[[ "${VERSION_ID}" == "22.04" ]] || { echo "Ubuntu 22.04 required (found ${PRETTY_NAME}); Humble binaries are Jammy-only."; exit 1; }
[[ "$(dpkg --print-architecture)" == "amd64" ]] || { echo "amd64 dev machine expected (Jetson: see docs/04_software/NATIVE_HUMBLE.md)"; exit 1; }

step "1. ROS 2 Humble apt source"
if [[ ! -f /etc/apt/sources.list.d/ros2.list && ! -f /etc/apt/sources.list.d/ros2.sources ]]; then
  sudo apt-get update && sudo apt-get install -y curl gnupg lsb-release software-properties-common locales
  sudo locale-gen en_US en_US.UTF-8 && sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8
  sudo add-apt-repository -y universe
  sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg
  echo "deb [arch=amd64 signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu jammy main" \
    | sudo tee /etc/apt/sources.list.d/ros2.list >/dev/null
fi

step "2. ROS / Nav2 / Gazebo packages (docker/Dockerfile.sim list)"
sudo apt-get update
sudo apt-get install -y --no-install-recommends \
  build-essential git curl gnupg python3-pip \
  python3-colcon-common-extensions python3-jsonschema python3-paho-mqtt python3-rosdep python3-yaml \
  ros-humble-desktop ros-humble-navigation2 ros-humble-nav2-bringup ros-humble-nav2-collision-monitor \
  ros-humble-nav2-velocity-smoother ros-humble-pointcloud-to-laserscan ros-humble-robot-localization \
  ros-humble-rmw-cyclonedds-cpp ros-humble-ros-gz ros-humble-slam-toolbox ros-humble-teleop-twist-keyboard \
  ros-humble-twist-mux
[[ -f /etc/ros/rosdep/sources.list.d/20-default.list ]] || sudo rosdep init
rosdep update --rosdistro humble

step "3. tracked-vehicle physics: DART ${DART_TAG} + ign-physics ${IGN_PHYSICS_VERSION} dartsim plugin (ADR 2026-10-28)"
installed="$(dpkg-query -W -f='${Version}' libignition-physics5-dartsim)"
[[ "${installed}" == ${IGN_PHYSICS_VERSION}-* ]] || { echo "libignition-physics5-dartsim ${installed} != ${IGN_PHYSICS_VERSION}"; exit 1; }
plugin="/usr/lib/$(gcc -print-multiarch)/ign-physics-5/engine-plugins/libignition-physics5-dartsim-plugin.so.${IGN_PHYSICS_VERSION}"
if [[ -f /opt/dart613/include/dart/constraint/ContactSurface.hpp && -f /etc/ld.so.conf.d/dart613.conf ]] \
   && ldd "${plugin}" | grep -q /opt/dart613; then
  echo "already installed (plugin links /opt/dart613)"
else
  sudo apt-get install -y --no-install-recommends cmake pkg-config libeigen3-dev libfcl-dev libccd-dev libassimp-dev \
    liboctomap-dev libbullet-dev libode-dev libtinyxml2-dev liburdfdom-dev \
    libboost-system-dev libboost-filesystem-dev libboost-regex-dev
  work="$(mktemp -d)"; cd "${work}"
  git clone -q --depth 1 --branch "${DART_TAG}" https://github.com/dartsim/dart.git
  cmake -S dart -B dart/build -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/opt/dart613 \
    -DDART_BUILD_DARTPY=OFF -DDART_BUILD_EXTRAS=OFF -DDART_BUILD_GUI_OSG=OFF -DDART_ENABLE_SIMD=OFF -DBUILD_TESTING=OFF
  cmake --build dart/build -j"${JOBS}" && sudo cmake --install dart/build
  test -f /opt/dart613/include/dart/constraint/ContactSurface.hpp
  git clone -q --depth 1 --branch "ignition-physics5_${IGN_PHYSICS_VERSION}" https://github.com/gazebosim/gz-physics.git
  cmake -S gz-physics -B gz-physics/build -DCMAKE_BUILD_TYPE=Release -DCMAKE_PREFIX_PATH=/opt/dart613 \
    -DBUILD_TESTING=OFF -DSKIP_bullet=ON -DSKIP_tpe=ON | tee configure.log
  grep -q "dart/constraint/ContactSurface.hpp - found" configure.log
  cmake --build gz-physics/build --target ignition-physics5-dartsim-plugin -j"${JOBS}"
  test -f "${plugin}"
  sudo cp "${plugin}" "${plugin}.jammy-orig" 2>/dev/null || true
  sudo cp "gz-physics/build/lib/libignition-physics5-dartsim-plugin.so.${IGN_PHYSICS_VERSION}" "${plugin}"
  echo /opt/dart613/lib | sudo tee /etc/ld.so.conf.d/dart613.conf >/dev/null && sudo ldconfig
  ! ldd "${plugin}" | grep -q "not found"
  cd "${ROOT}" && rm -rf "${work}"
fi
# An apt upgrade of this package would silently put the stock plugin back (tracks stop moving).
sudo apt-mark hold libignition-physics5-dartsim >/dev/null

step "4. GLIM ${GLIM_VERSION} (koide3 PPA, CPU build; ADR 2026-11-04)"
if [[ ! -f /etc/apt/sources.list.d/koide3_ppa.list ]]; then
  curl -fsSL --compressed https://koide3.github.io/ppa/ubuntu2204/KEY.gpg | sudo gpg --dearmor -o /etc/apt/trusted.gpg.d/koide3_ppa.gpg
  echo "deb [signed-by=/etc/apt/trusted.gpg.d/koide3_ppa.gpg] https://koide3.github.io/ppa/ubuntu2204 ./" \
    | sudo tee /etc/apt/sources.list.d/koide3_ppa.list >/dev/null
  sudo apt-get update
fi
sudo apt-get install -y --no-install-recommends --allow-change-held-packages \
  libboost-all-dev libglfw3-dev libiridescence-dev libmetis-dev \
  "libgtsam-points-dev=${GLIM_VERSION}" "ros-humble-glim=${GLIM_VERSION}-0jammy" "ros-humble-glim-ros=${GLIM_VERSION}-0jammy"
sudo apt-mark hold libgtsam-points-dev ros-humble-glim ros-humble-glim-ros >/dev/null
sudo ldconfig

step "5. detector runtime (detections:=true; user site, numpy < 2 for the Humble binaries)"
python3 -m pip install --user --quiet "numpy<2" "onnxruntime==${ONNXRUNTIME_VERSION}"

step "5b. DDS socket receive buffers (EXP_NET_001)"
# CycloneDDS asks for 8 MiB (compatibility/cyclonedds.xml); the kernel default cap of 208 kB dropped
# large best-effort samples such as /mapping/points.
echo "net.core.rmem_max=8388608" | sudo tee /etc/sysctl.d/60-ika-dds.conf >/dev/null
sudo sysctl -q -p /etc/sysctl.d/60-ika-dds.conf

step "6. workspace dependencies"
# ROS setup files read unset variables (AMENT_TRACE_SETUP_FILES): source them without nounset.
set +u; source /opt/ros/humble/setup.bash; set -u
rosdep install --from-paths "${ROOT}/ros2_ws/src" --ignore-src -r -y --rosdistro humble \
  --skip-keys "glim_ros rover_interfaces" || echo "rosdep reported missing keys (see above)"

step "7. drift from compatibility/native_humble_versions.yaml"
python3 - "${ROOT}/compatibility/native_humble_versions.yaml" <<'PY'
import subprocess, sys, yaml
ref = yaml.safe_load(open(sys.argv[1]))
drift = 0
for group in ("packages", "hold"):
    for pkg, want in ref[group].items():
        got = subprocess.run(["dpkg-query", "-W", "-f=${Version}", pkg], capture_output=True, text=True).stdout.strip()
        if got != want:
            drift += 1
            print(f"  DRIFT {pkg}: image {want}, here {got or 'missing'}")
print("  no drift" if not drift else f"  {drift} package(s) differ from the image: note it in the experiment record")
PY

step "done"
echo "Next, in every shell: source ${ROOT}/scripts/native_env.sh"
echo "Build: cd ${ROOT}/ros2_ws && colcon build --symlink-install"
echo "Smoke: bash ${ROOT}/scripts/run_sim_acceptance.sh test_sim_smoke"
