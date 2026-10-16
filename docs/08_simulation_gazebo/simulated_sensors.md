# Simulated Sensors

The canonical Fortress rover simulates:

- One 4D/3D LiDAR point cloud.
- IMU.
- GNSS.
- Wheel/track odometry.
- One front RGB camera and camera info.
- One generic single-head ground-detector reading source with seeded inert virtual targets, health/quality and faults.

All adapters use Interface v1 topic/frame names. Before selection, sensor rate, FOV, noise, detector response/swath/height and transforms are labeled placeholders. After hardware freeze they are traced to the exact BOM/datasheet/CAD revision; after receipt they are calibrated/correlated where measurable. No stereo, surround, 360 or top camera is active scope.

Acceptance: clock/TF valid, streams use expected messages/QoS, 3D mapper/Nav2/perception consume them, anomaly/keep-out/replan works, and Gateway outward contract matches Fake/Physical modes. Simulation does not validate real detector performance.
