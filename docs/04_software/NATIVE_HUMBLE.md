# Native ROS 2 Humble on Ubuntu 22.04 (ADR 2026-12-02)

The ROS side runs directly on the machine instead of in the `ika-dev-sim` container; Docker stays for AI inference, the Ground Station frontend/backend and throw-away brokers. The tank computer (Jetson Orin NX 16 GB, JetPack 6 = Ubuntu 22.04) runs Humble natively as well, so the developer machine and the tank use the same layout. Containers remain a supported path for team members who keep Ubuntu 24.04 (give them the GPU: [DEVELOPMENT_ENVIRONMENT.md](DEVELOPMENT_ENVIRONMENT.md#simulation-gpu-2026-12-02)).

Performance note: running natively does not by itself lower the CPU load; the container added no measurable overhead. The large cost was software sensor rendering without the GPU ([EXP_PERF_001](../../workspaces/rover_core/experiments/EXP_PERF_001.md)).

## 1. Fresh Ubuntu 22.04.5 (amd64)

1. Before wiping anything: boot the 22.04.5 live USB, try Wi-Fi, display, audio, touchpad. Newer laptops can need a newer kernel or an out-of-tree Wi-Fi driver; keep an Ethernet cable at hand.
2. NVIDIA: RTX 50-series laptops are reported to work on 22.04 only with the open driver (`nvidia-driver-570-open` or newer from `ppa:graphics-drivers/ppa`). Check with `nvidia-smi`.
3. Docker (for AI/frontend) and the NVIDIA Container Toolkit as in the vendor instructions.

## 2. ROS stack (same as `docker/Dockerfile.sim`)

```bash
cd <repo>
bash scripts/setup_native_humble.sh        # ROS Humble, Nav2, Gazebo Fortress, DART 6.13.2 track plugin, GLIM 1.2.2
source scripts/native_env.sh                # every shell (or add to ~/.bashrc); profile oguzhan by default
cd ros2_ws && colcon build --symlink-install
```

- `setup_native_humble.sh` is idempotent and reports package drift from [`compatibility/native_humble_versions.yaml`](../../compatibility/native_humble_versions.yaml) (the image's versions). Drift is recorded in experiment records, not silently accepted.
- `libignition-physics5-dartsim`, GLIM and gtsam_points are held (`apt-mark hold`): an upgrade of the physics package would put back the stock plugin and the tracks would stop moving (ADR 2026-10-28).
- `native_env.sh` exports the same variables the containers get from `compatibility/env/<profile>.env.example`, with `CYCLONEDDS_URI` pointing to this checkout and `IGN_PARTITION=GZ_PARTITION`.

## 3. Tests

```bash
bash scripts/run_sim_acceptance.sh test_sim_smoke                     # one test
IKA_SIM_NATIVE=1 IKA_CANDIDATE_COMMIT=$(git rev-parse --short HEAD) \
  bash scripts/run_sim_repeats.sh test_sim_terrain_mountain:10         # repeated, counted runs
```

In native mode the repeat runner kills this user's leftover ROS/Gazebo processes before every run (the container restart did that before); do not keep your own ROS session open during counted runs. One Gazebo at a time still applies.

## 4. First-run acceptance on the native machine

Before native results are compared with container results: smoke suite ×1, then mountain, rough and mapping ×3 each, with the package drift report. Differences are written to an experiment record.
