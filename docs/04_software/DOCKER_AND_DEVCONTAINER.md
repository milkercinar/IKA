# Docker and Dev Container

## Files

- `docker/Dockerfile.ros`: Humble ros-base, CycloneDDS and colcon.
- `docker/Dockerfile.sim`: desktop ROS, Fortress bridge, RViz/Nav2/SLAM tooling.
- `docker/Dockerfile.ai`: generic CPU-first AI development and ONNX tooling; host GPU optional.
- `docker/Dockerfile.jetson`: intentionally non-buildable placeholder until JetPack is finalized.
- `docker/docker-compose.yml`: `ros`, `sim`, `ai` profiles.
- `.devcontainer/devcontainer.json`: Linux ROS developer entry point.
- `docker/docker-compose.override.example.yml`: optional Ubuntu 24.04.4/X11 and NVIDIA local override template.

## Principles

No hardcoded `/dev/video*`, GPU runtime, display socket or serial device. Developers add a local compose override after confirming devices. Copy the matching `compatibility/env/<person>.env.example` to ignored `.env`, then run `bash compatibility/validate_runtime_env.sh .env`. The root `.env.example` and `compatibility/environment.example` deliberately have blank identity fields and are not personal defaults. Compose requires non-empty profile/domain/partition/rover/mode values; Dev Container initialization also rejects a tuple that does not match `compatibility/runtime_profiles.yaml`.

Run Compose from the repository root with the explicit local file, for example:

```bash
docker compose --env-file .env -f docker/docker-compose.yml --profile ros up --build
```

Select `sim` or `ai` as appropriate. Never reuse another person's profile. Change `ROS_DOMAIN_ID`, `GZ_PARTITION` and `ROVER_ID` only as the registered tuple; the `integration` template requires a named coordinator.

The base files are scaffolds. Image tags and package availability must be checked during first networked build and then pinned more tightly if needed. amd64/arm64 differences must be recorded; do not assume every Gazebo/ML dependency has identical support.

The common Linux host is Ubuntu 24.04.4 LTS, but all Humble/Fortress project commands run in the Jammy container. A successful host Jazzy build is diagnostic only and is never substituted for the target-container test.
