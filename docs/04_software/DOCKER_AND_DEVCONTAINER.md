# Docker and Dev Container

## Files

- `docker/Dockerfile.ros`: Humble ros-base, CycloneDDS and colcon.
- `docker/Dockerfile.sim`: desktop ROS, Fortress bridge, RViz/Nav2/SLAM tooling.
- `docker/Dockerfile.ai`: generic CPU-first AI development and ONNX tooling; host GPU optional. Python packages are pinned (`numpy<2`, torch 2.14.1, torchvision 0.29.1, onnx 1.23.2, onnxruntime 1.23.2; pycocotools 2.0.11 for COCO detection evaluation, in its own layer); `numpy<2` is required because Jammy `python3-opencv` and `ros-humble-cv-bridge` are built against NumPy 1.x. The torch wheel bundles CUDA 13.0, so container GPU use needs a host NVIDIA driver >= 580 plus NVIDIA Container Toolkit and the local `gpus: all` override.
- `docker/Dockerfile.jetson`: intentionally non-buildable placeholder until JetPack is finalized.
- `docker/docker-compose.yml`: `ros`, `sim`, `ai` profiles.
- `.devcontainer/devcontainer.json`: Oğuzhan/Rover Core entry point using the sim image.
- `.devcontainer/ai-perception/devcontainer.json`: İlker/Baran generic AI entry point.
- `docker/docker-compose.override.example.yml`: optional Compose X11 and NVIDIA local override template.

## Principles

No hardcoded `/dev/video*`, GPU runtime or serial device. The Linux-only Rover Core devcontainer passes the host `DISPLAY` value and mounts `/tmp/.X11-unix`, which is the frozen Ubuntu 24.04.4/X11 GUI path for Gazebo and RViz. GPU and physical devices still require a reviewed local override; they are never assumed in shared files. Copy the matching `compatibility/env/<person>.env.example` to ignored `.env`, then run `bash compatibility/validate_runtime_env.sh .env`. The root `.env.example` and `compatibility/environment.example` deliberately have blank identity fields and are not personal defaults. Compose requires non-empty profile/domain/partition/rover/mode values; Dev Container initialization also rejects a tuple that does not match `compatibility/runtime_profiles.yaml`.

Both Linux devcontainer definitions declare `hostRequirements.gpu="optional"`. This is a portability hint: machines without an NVIDIA GPU still open the CPU-capable environment. Actual local GPU access still requires a compatible driver, NVIDIA Container Toolkit and an untracked Compose/devcontainer override such as the commented `gpus: all` example. Never make the team container fail merely because a member has no discrete GPU.

### First X11/Gazebo use

Before reopening the Rover Core container, check that `DISPLAY` is non-empty and the matching `/tmp/.X11-unix` socket exists. If the X server rejects the connection, permit only the current local user:

```bash
xhost +si:localuser:$(id -un)
```

The server-interpreted family is lowercase `si` (xhost(1)); some xhost builds reject `+SI:` with "unknown address family" (İlker's host, 2026-11-07). Do not use broad `xhost +`. Revoke the entry with the matching `xhost -si:localuser:$(id -un)` when it is no longer needed. macOS Ground Station development does not use this X11/Gazebo path.

After **Reopen in Container**, confirm the same `DISPLAY` value and mounted X11 socket before launching Gazebo/RViz. A socket-visible check proves only transport setup; the first real GUI launch must still be recorded in the Rover Core worklog. If GUI forwarding fails, headless simulation remains valid for automated tests but is not evidence that the GUI path works.

`Dockerfile.sim` also installs CPU `onnxruntime` 1.23.2 (same pin as `Dockerfile.ai`, `numpy<2`) for the optional front-camera detector `sim.launch.py detections:=true` (ADR 2026-11-24 "R11/R15 Algılama"); the ONNX model files come from `ai/tools/fetch_models.sh` (`ai/models/README.md`), not from the image.

`Dockerfile.sim` also compiles upstream DART 6.13.2 and rebuilds the ign-physics 5.4.0 dartsim plugin against it so Gazebo Fortress tracked vehicles actually move (ADR 2026-10-28). This adds roughly 10-15 minutes to a clean image build; the build stops if the installed ign-physics version or the contact-surface detection changes. After pulling this change, rebuild the sim image (`docker compose ... --profile sim build` or **Rebuild Container**); an older image starts but the rover's tracks do not propel it.

Hybrid-graphics laptops (Intel iGPU drives the display, NVIDIA dGPU present): without PRIME offload, Gazebo/RViz inside the container fall back to software OpenGL (`libGL error ... iris`). On such a host add `gpus: all` plus `NVIDIA_DRIVER_CAPABILITIES=all`, `__NV_PRIME_RENDER_OFFLOAD=1` and `__GLX_VENDOR_LIBRARY_NAME=nvidia` in the **local** override (see `docker/docker-compose.override.example.yml`); with `docker run` pass the same `--gpus all -e ...` flags. These variables break OpenGL on hosts without an NVIDIA driver, so they never go into the shared devcontainer or Compose file. Verified 2026-10-28 on the reference HP Victus: `nvidia-smi` listed `ign gazebo gui` as a graphics process. On 2026-11-07 this agent session found `nvidia-container-cli 1.20.0` but `nvidia-smi` could not communicate with the driver; this is not a current GPU acceptance result. Host owner should verify host `nvidia-smi`, then container `nvidia-smi`, then Gazebo render process before claiming acceleration. After a host NVIDIA driver update, reboot before using `--gpus all` (a driver/library version mismatch makes container GPU startup fail).

Shared images create/use non-root user `ika` (UID/GID build args default 1000) so bind-mounted source/build files do not become root-owned. If a host uses a different UID/GID, pass matching build args in a local override; do not change the team default silently.

Run Compose from the repository root with the explicit local file, for example:

```bash
docker compose --env-file .env -f docker/docker-compose.yml --profile ros up --build
```

Select `sim` or `ai` as appropriate. `ros` is lightweight tooling; it is not Oğuzhan's Gazebo/Nav2 environment. Never reuse another person's profile. Change `ROS_DOMAIN_ID`, `GZ_PARTITION` and `ROVER_ID` only as the registered tuple; the `integration` template requires a named coordinator.

The base files are development baselines. On 2026-10-07 the `sim` image built successfully on amd64, resolved Humble packages for Fortress/`ros_gz`, Nav2, Collision Monitor, Velocity Smoother, SLAM Toolbox, `robot_localization`, `pointcloud_to_laserscan` and CycloneDDS, built all ten repository package skeletons inside the target container, and ran the Fortress 6.18.0 headless empty world. This does not yet validate the canonical rover spawn, TF or sensor bridges. amd64/arm64 differences must be recorded; do not assume every Gazebo/ML dependency has identical support.

The common Linux host is Ubuntu 24.04.4 LTS, but all Humble/Fortress project commands run in the Jammy container. A successful host Jazzy build is diagnostic only and is never substituted for the target-container test. Compose hard-pins `ROS_DISTRO=humble` and deliberately does not interpolate a host `ROS_DISTRO`; this prevents a host with `/opt/ros/jazzy` sourced from redirecting the container entrypoint to a nonexistent `/opt/ros/jazzy/setup.bash`.

`.github/workflows/contracts.yml` validates JSON schemas/examples, active JSON/YAML/XML, local Markdown links, all runtime tuples and Compose resolution. A local target image/package/headless-world test has passed; CI image/Gazebo runtime tests should be added after a minimal canonical launch exists and runtime/caching cost is accepted.

The canonical Humble command-chain launch is `rover_navigation/launch/safe_navigation.launch.py`. It is intentionally separate from the still-pending canonical Gazebo rover spawn launch. Humble's upstream `nav2_bringup/navigation_launch.py` is not a project entry point because its default command remaps do not preserve the single `/cmd_vel` authority rule.
