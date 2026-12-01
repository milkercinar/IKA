# rover_description

Canonical URDF/Xacro and fixed frame ownership for the single İKA digital twin.

Status: **R1 done — generic simulation-only tracked rover (fidelity L1).** Every dimension, mass and sensor pose is a labeled placeholder from [`config/simulation/sandbox_dimensions.yaml`](../../../config/simulation/sandbox_dimensions.yaml); none is a measurement, datasheet value or CAD output. No project hardware exists ([CURRENT_HARDWARE_STATE.md](../../../docs/03_hardware/CURRENT_HARDWARE_STATE.md)).

## Model

```text
base_link            chassis box (collision + visual)
├── left_track       rigid track link, stadium collision (belt box + 2 rollers)
├── right_track      rigid track link, stadium collision
├── lidar_link       4D/3D LiDAR marker on a mast
├── imu_link
├── gnss_link
└── camera_front_link
    └── camera_front_optical_frame   (+Z forward, +X right, +Y down)
```

- Tracked locomotion is simulated in Gazebo Fortress with `TrackedVehicle` + `TrackController` (R2/R4). Tracks move by contact surface velocity, so there are **no rotating joints**; every transform is static and `joint_state_publisher` is not needed.
- `base_link` is centered in x/y at the track centerline height. `base_footprint` (ROS 1.5.0) is not in the URDF: it is derived at runtime by `rover_localization/base_footprint_publisher` (level ground point, Nav2's base frame).
- Track joints carry `<preserveFixedJoint>` so the track links stay separate in SDF for `TrackController`.
- Frame names follow [`compatibility/frames.yaml`](../../../compatibility/frames.yaml); `left_track`/`right_track` are structural frames (ADR 2026-10-09).

## Files

| File | Purpose |
| --- | --- |
| `urdf/ika_rover.urdf.xacro` | Entry point; loads the two config files |
| `urdf/tracked_base.xacro` | Chassis and tracks; CAD-or-primitive visual macro |
| `urdf/sensors.xacro` | Sensor frames from `sensor_mounts` |
| `urdf/inertial.xacro` | Box/cylinder inertia helpers |
| `config/visual_assets.yaml` | Visual mode and per-link CAD mesh slots; cosmetic sensor marker sizes |
| `config/sandbox_dimensions.yaml` | Installed from the repository root single source (not a copy in Git) |
| `launch/description.launch.py` | `robot_state_publisher` (`use_sim_time` argument) |
| `launch/display.launch.py` | Description plus RViz (`rviz/rover.rviz`) |
| `test/test_description.py` | R1 acceptance tests |

## Placing Ahmet's CAD later

1. Export reviewed meshes per link (`base_link`, `left_track`, `right_track`) into this package (for example `meshes/`) and record the CAD/BOM revision in [`config/mechanical/cad_handoff.yaml`](../../../config/mechanical/cad_handoff.yaml).
2. In `config/visual_assets.yaml` set `mode: cad_mesh` and fill each link's `uri` (`package://rover_description/meshes/...`), `xyz`/`rpy` offset and `scale` (for example `0.001` for millimetre exports).
3. Only visuals change. Link names, frame origins and simple collision shapes stay as they are, so Gazebo, Nav2 and every topic keep working. Replacing sandbox dimensions with CAD values is a separate reviewed step (ADR + BOM/CAD revision).

## Use (inside the Jammy/Humble container)

```bash
cd /workspace/IKA/ros2_ws
colcon build --packages-select rover_description
source install/setup.bash
ros2 launch rover_description display.launch.py          # RViz check
colcon test --packages-select rover_description && colcon test-result --verbose
```

RViz needs the X11 socket and `DISPLAY` (Rover Core devcontainer provides them).
