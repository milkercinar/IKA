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

On Ubuntu 24.04.4 install Docker, VS Code and Dev Containers; clone the repository; copy the matching `compatibility/env/<person>.env.example` to the untracked root `.env`; run `bash compatibility/validate_runtime_env.sh .env`; then choose **Reopen in Container**. The Dev Container refuses a missing/mismatched identity tuple instead of silently selecting Oğuzhan. The default devcontainer is ROS base. X11/GPU settings belong in a local override based on `docker/docker-compose.override.example.yml`; do not hardcode devices in shared files.

## Zeynep / macOS Workflow

Run React/equivalent frontend, FastAPI backend, MQTT/WebSocket, DB/map and Fake Rover natively on macOS. Do not require Gazebo GUI or a full local ROS install.

Zeynep starts with `cp compatibility/env/zeynep.env.example .env` and validates it with `bash compatibility/validate_runtime_env.sh .env`. ROS identity fields remain reserved for remote/integration isolation even when the native Ground Station process does not consume DDS.

Integration:

```text
Ubuntu machine: ROS 2/Gazebo -> Rover Gateway
Private Tailscale: MQTT/API/WebSocket/SSH
Zeynep Mac: Ground Station
```

Full build/ROS access uses Tailscale + VS Code Remote SSH into the Ubuntu machine/container. An arm64 Humble `ros-base` container is allowed for lightweight tests, but it is not the primary Gazebo workflow.

## Networking Rules

DDS remains inside rover/dev LAN/container network. Do not expose ROS 2 to public internet and do not make raw DDS over Tailscale the primary design. Expose only required authenticated Gateway services. Never commit credentials.

## Jetson

Laptop AI container and Jetson deployment image are different products. Jetson is ARM64 and must use an NVIDIA base matching the board's finalized JetPack/CUDA/TensorRT. Until that image is known, `Dockerfile.jetson` remains a documented placeholder.
