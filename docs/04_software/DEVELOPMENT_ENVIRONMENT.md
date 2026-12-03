# Development Environment

Status: Frozen platform v0.1.

## Supported Matrix

- Linux host standard: Ubuntu 24.04.4 LTS, 64-bit amd64.
- Container: Ubuntu 22.04 Jammy.
- ROS 2 Humble, RMW CycloneDDS.
- Gazebo Fortress with the Humble-supported bridge packages.
- Python 3.10, C++17, colcon.
- Host: Ubuntu 24.04.4 LTS for full ROS/Gazebo; macOS for Ground Station.
- Architectures: amd64 and arm64 where upstream images/packages support them.

The host and project runtime are deliberately different: Ubuntu 24.04.4 runs Docker/VS Code; ROS 2 Humble and Fortress run inside Ubuntu 22.04 Jammy. Do not validate the project against a host-installed Jazzy/other ROS environment. See [HOST_MACHINE_STANDARD.md](HOST_MACHINE_STANDARD.md).

## Linux Workflow

On Ubuntu 24.04.4 install Docker, VS Code and Dev Containers; clone the repository; run `bash scripts/sync_develop.sh` for a clean new task; copy the matching `compatibility/env/<person>.env.example` to the untracked root `.env`; run `bash compatibility/validate_runtime_env.sh .env`; then choose **Reopen in Container**. The Dev Container refuses a missing/mismatched identity tuple instead of silently selecting Oğuzhan. Root `.devcontainer/devcontainer.json` is the Rover Core simulation environment and maps the Linux X11 display socket for Gazebo/RViz; AI uses its role-specific config. GPU is declared optional and physical device/GPU runtime settings belong in a local override based on `docker/docker-compose.override.example.yml`; do not hardcode them in shared files.

Git integration/release rules are canonical in [GIT_WORKFLOW.md](GIT_WORKFLOW.md): normal completed work must reach `origin/develop`; only an accepted release is promoted from `develop` to `main`.

## Ground Station Workflow — Zeynep/macOS

Run React/equivalent frontend, FastAPI backend, MQTT/WebSocket, DB/map and Fake Rover natively on macOS. Do not require Gazebo GUI or a full local ROS install.

Zeynep starts with `cp compatibility/env/zeynep.env.example .env` and validates it with `bash compatibility/validate_runtime_env.sh .env`. ROS identity fields remain reserved for remote/integration isolation even when a native Ground Station process does not consume DDS. Ground Station uses one MQTT/API/schema architecture across Fake/Gazebo/future Physical providers.

Integration:

```text
Ubuntu machine: ROS 2/Gazebo -> Rover Gateway
Private Tailscale: MQTT/API/WebSocket/SSH
Zeynep Mac: Ground Station
```

Full build/ROS access uses Tailscale + VS Code Remote SSH into the Ubuntu machine/container. An arm64 Humble `ros-base` container is allowed for lightweight tests, but it is not the primary Gazebo workflow.

## Networking Rules

DDS remains inside rover/dev LAN/container network. Do not expose ROS 2 to public internet and do not make raw DDS over Tailscale the primary design. Expose only required authenticated Gateway services. Never commit credentials.

The shared `compatibility/cyclonedds.xml` uses automatic participant selection with `MaxAutoParticipantIndex=64` (32 until 2026-12-01; ROS 1.5.0's `base_footprint_publisher` pushed the survey test graph past 32 processes). Humble's bundled CycloneDDS default of 9 is too small for the canonical multi-process Nav2 graph plus acceptance tooling. Keep this common file in every ROS container; do not solve participant exhaustion by changing canonical topic names or adding launch namespaces. The same file asks for 8 MiB UDP receive buffers (EXP_NET_001); containers use the host kernel, so set `net.core.rmem_max=8388608` on the host (`/etc/sysctl.d/60-ika-dds.conf`, see [NATIVE_HUMBLE.md](NATIVE_HUMBLE.md)) or large best-effort clouds such as `/mapping/points` are dropped intermittently.

## Simulation GPU (2026-12-02)

Give every simulation container the NVIDIA GPU, headless ones included (`--gpus all` and `NVIDIA_DRIVER_CAPABILITIES=all`; see `docker/docker-compose.override.example.yml`). Gazebo renders the LiDAR and camera through EGL; without the GPU it falls back to Mesa software rendering on the CPU. [EXP_PERF_001](../../workspaces/rover_core/experiments/EXP_PERF_001.md): the same test ran 2.9x slower with 4x the CPU work on the flat world and 1.4x slower with 20-40 % more CPU work on the rough-terrain world; the container itself added no measurable overhead. Check inside the container: `nvidia-smi` lists the GPU and `/usr/share/glvnd/egl_vendor.d/10_nvidia.json` exists.

## Jetson

Laptop AI container and Jetson deployment image are different products. Jetson is ARM64 and must use an NVIDIA base matching the board's finalized JetPack/CUDA/TensorRT. Until that image is known, `Dockerfile.jetson` remains a documented placeholder.

## Last Target Validation

On 2026-10-07 the amd64 `ika-dev-sim` Jammy/Humble image built successfully, all ten ROS package skeletons built inside it, required ROS packages resolved, and Fortress 6.18.0 completed a headless empty-world run. Canonical rover spawn/TF/sensor verification remains pending because those implementations are still skeletons. See `compatibility/versions.yaml` and the shared handoff/status records.
