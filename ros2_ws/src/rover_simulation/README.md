# rover_simulation

Current core simulation plan includes seeded inert-target worlds and a hardware-independent synthetic ground-detector adapter publishing the contract 1.2 reading/status topics from `ground_detector_link`. Ground truth remains test-only; production anomaly nodes cannot read it. Exact physical response remains TBD until hardware characterization.

Gazebo Fortress worlds, plugins and bridges for the canonical rover.

Status: **R2 world/clock + R3 sensors and synthetic detector implemented** (tracked drive R4 pending). Implement only against the canonical Interface v1 and Architecture Freeze v0.1.

## Contents (R2)

| Path | Purpose |
| --- | --- |
| `worlds/ika_survey_field.sdf` | Canonical world: flat ground, visual 30 m × 30 m survey-field outline, static obstacles (two boxes, wall, pillar) and an ~8° ramp for later 3D/2.5D tests. Simulation-only; not a real site. |
| `launch/world.launch.py` | Starts Fortress (`headless:=true` for server only) and `ros_gz_bridge` from `config/gz_bridge.yaml`. Maps the project `GZ_PARTITION` to Fortress's `IGN_PARTITION`; fails if `GZ_PARTITION` is missing. Starts `ign gazebo` without a shell (unlike `ros_gz_sim/gz_sim.launch.py`), so Ctrl-C/launch shutdown really stops the server (ADR 2026-11-07 R7). |
| `config/gz_bridge.yaml` | Bridge mappings: `/clock`, R3 LiDAR/GNSS/camera to exact contract names, the IMU to private `/sim/sensors/imu/raw` (R5) and the test-only `/sim/ground_truth/odometry`. Publisher QoS is derived at launch from the installed `contract/topic_contract.yaml` + `qos_profiles.yaml`. |
| `config/synthetic_ground_targets.yaml` | Test-only ground-truth scenario: seed, detector config/fault injection and inert virtual targets. The launch spawns visual-only markers from it. |
| `scripts/synthetic_ground_detector.py` | Synthetic ground-detector adapter publishing `/sensors/ground_detector/{reading,status}` (see `docs/08_simulation_gazebo/SYNTHETIC_GROUND_DETECTOR.md`). |
| `scripts/sim_sensor_fault_gate.py` | R12 test hook, started only with `lidar_fault_gate:=true`: the bridge then publishes the LiDAR on private `/sim/sensors/lidar/points_raw` and the gate forwards the serialized clouds unchanged to `/sensors/lidar/points` until its runtime parameter `suspend` is set (simulated LiDAR loss, EXP_SURVEY_006). |
| `scripts/sim_imu_adapter.py` | Sim IMU adapter (R5): republishes `/sim/sensors/imu/raw` as contract `/sensors/imu/data` with diagonal covariance from `sensor_models.yaml`, because Fortress bridges zero covariance. |
| `test/test_synthetic_detector.py` | Unit tests for the detector model and fault handling (no Gazebo). |
| `test/test_sim_imu_adapter.py` | Unit test for the IMU covariance adapter. |
| `test/test_sim_sensor_fault_gate.py` | Unit test for the fault gate and its bridge remap (the default bridge stays direct). |

The world loads the Sensors (ogre2), IMU and NavSat systems and a simulation-only georeference copied from `config/simulation/sensor_models.yaml` (CI checks drift). Headless runs add `--headless-rendering` (EGL) for the LiDAR/camera. Sensor plugins live in `rover_description/urdf/gazebo_sensors.xacro`.

`/sim/*` is a simulation-private, test-only namespace (ADR 2026-10-28): production autonomy/perception/Gateway/Ground Station code must never subscribe to it.

R4 adds the tracked drive: `rover_description/urdf/gazebo_drive.xacro` (TrackedVehicle + per-track TrackController, track friction) and the private `/sim/vehicle/cmd_vel` / `/sim/vehicle/odometry` bridge entries used only by `rover_vehicle`'s Gazebo adapter. Real track motion needs the DART 6.13 contact-surface build in `docker/Dockerfile.sim`.

Physics step is 4 ms (as in the upstream Fortress tracked-vehicle example). Sensor links are merged into `base_link` by SDF conversion; only the track links stay separate (`preserveFixedJoint`). Every sensor plugin therefore sets its ROS `frame_id` with `ignition_frame_id`. Fortress applies NavSat horizontal noise in degrees; the Xacro converts the metre value.
 Environment-specific adapters may differ; public topic/frame/Gateway semantics may not. Unknown hardware parameters remain TBD.

Each selected physical component requires a geometry reference plus behavior plugin/adapter/fault model. Fidelity states follow `DIGITAL_TWIN_FIDELITY_PLAN.md`; CAD appearance alone is not accepted simulation behavior. The generic tracked sandbox (Fortress `TrackedVehicle`/`TrackController`) is explicitly non-canonical for fabrication.
