# Presentation Outline

1. Problem: hazardous/difficult areas and operator risk.
2. TURAN Robotics brand, TURAN BARS modular product and `IKA` repository; BÖRÜ historical name.
3. Physical tracked rover primary target; simulation contingency.
4. Architecture Freeze v0.1 and Fake/Gazebo/Real parity.
5. One LiDAR + IMU + GNSS/RTK + odometry + front RGB + logical ground-detector architecture; physical models TBD.
6. Core 3D mapping, 2.5D traversability, localization/Nav2/vehicle safety.
7. Mine-aware bounded coverage: indication -> suspected hazard -> keep-out/replan; no clearance claim.
8. Visual detection/segmentation, ground-anomaly evidence and future Jetson deployment.
9. Ground Station survey polygon, layered 3D/coverage/hazard/route view, telemetry and video.
10. Experiment metrics and paper/thesis workflow.
11. Risks, TBD hardware and procurement contingency.
12. Minimum front RGB–LiDAR colored cloud as core requirement; broader multi-camera coverage/panorama as unimplemented product target.
13. Removable front ground-survey module as design target, with module-free baseline navigation; robot arm/Drone Dock later ideas.

Do not present robot arm or Drone Dock as current SDP implementation. Multi-camera/panorama is a product target, not an installed rig or demonstrated feature. Airy 96 and UM982 are candidates, not procured hardware. Present mine-aware survey as current academic core, never as certified detection/clearance or a human-safe-route guarantee. Concept images are not CAD/test evidence.

