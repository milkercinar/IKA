# Simulated Sensors

The canonical Fortress rover simulates:

- One 4D/3D LiDAR point cloud.
- IMU.
- GNSS.
- Wheel/track odometry.
- One front RGB camera and camera info.
- One generic single-head ground-detector reading source with seeded inert virtual targets, health/quality and faults.

Implementation status (R3, 2026-10-28): all of the above except odometry (R4) run in Gazebo through `ros2 launch rover_bringup sim.launch.py`. Generic parameters are in `config/simulation/sensor_models.yaml` (simulation-only): 16-channel 360° GPU LiDAR at 10 Hz (0.4-40 m), 1280×720 front camera 90° HFOV at 15 Hz, IMU 100 Hz, GNSS 5 Hz with 0.5 m horizontal / 1.0 m vertical noise around a simulation-only georeference. The bridge exposes exact contract names with contract-derived QoS; `rover_bringup/test/test_sim_sensors.py` verifies name/type/frame/QoS/sim-time and the absence of alias topics.

2026-11-04 (R6 ilk dilimi): the LiDAR now follows the TURAN candidate RoboSense Airy 96 datasheet (`sim_sensors_v0.3`: 96 × 900 rays, 0-90° vertical, 0.1-60 m, 10 Hz) mounted dome-forward (pitch +90°) on an assumed upper-front bracket; the rover envelope copies Oğuzhan's as-is measurements. It is a candidate profile, not a selected or calibrated device.

R5 (2026-10-28): Fortress bridges IMU covariance as zero, so the IMU is bridged to simulation-private `/sim/sensors/imu/raw` and `rover_simulation/sim_imu_adapter.py` publishes the contract `/sensors/imu/data` with diagonal covariance from `sensor_models.yaml` (`sim_sensors_v0.2`). The local EKF (`rover_localization`) consumes it with track odometry; see `docs/05_autonomy/localization_sensor_fusion.md`.

All adapters use Interface v1 topic/frame names. Before selection, sensor rate, FOV, noise, detector response/swath/height and transforms are labeled placeholders. After hardware freeze they are traced to the exact BOM/datasheet/CAD revision; after receipt they are calibrated/correlated where measurable. No stereo, surround, 360 or top camera is active scope.

Acceptance: clock/TF valid, streams use expected messages/QoS, 3D mapper/Nav2/perception consume them, anomaly/keep-out/replan works, and Gateway outward contract matches Fake/Physical modes. Simulation does not validate real detector performance.
