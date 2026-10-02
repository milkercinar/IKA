# Roadmap

## Core Sequence

1. Freeze contracts/dev environment (v0.1 complete as design).
2. Fake Rover + Ground Station mission/telemetry contract.
3. Canonical Fortress rover with LiDAR, IMU, GNSS, odometry and front RGB camera.
4. Localization/SLAM/map and Nav2 single-target mission.
5. Detection/segmentation and stable ROS output.
6. Jetson, vehicle, safety and controlled physical integration.
7. Repeated end-to-end scenario and measured field results.
8. Optional RGB–LiDAR colored point cloud only after core acceptance.

Integrate every 1–2 weeks using target selection -> navigate -> map -> observe -> report.

## Contingency

If procurement/sponsorship blocks the physical rover, deliver the same mission on the canonical simulation with documented limitations. Do not fork the contract.

## Future

Drone Dock and autonomous drone are later-period vision. Beach cleaner, robot arm and mine detector are not on the current roadmap.

