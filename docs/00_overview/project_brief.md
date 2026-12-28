# Project Brief

TURAN BARS is the modular autonomous tracked platform developed by TURAN Robotics (repository `IKA`). The Senior Design software demonstration is validated in simulation; a physical rover remains the primary longer-term integration target. The same interfaces power Fake, Gazebo and future physical providers. Current product scope and proof limits: [TURAN_PRODUCT_ARCHITECTURE.md](TURAN_PRODUCT_ARCHITECTURE.md).

Current state (2026-11-04): a partial tracked/drive/battery/Jetson/RC platform is `reported_present_unverified`; major sensors and removable mission module are not present. Software development proceeds through Fake/Gazebo/replay; physical motion remains gated. Airy 96, UM982 and multi-camera panorama are candidates/targets, not received inventory. [CURRENT_HARDWARE_STATE.md](../03_hardware/CURRENT_HARDWARE_STATE.md) is authoritative.

Core subsystems are Rover Core (ROS 2, localization, SLAM, Nav2, vehicle integration), AI/Perception (front-camera detection/segmentation and Jetson deployment), Ground Station (mission/telemetry/video/detections) and Common Platform (contracts, digital twin, Gateway, testing).

The frozen development stack is ROS 2 Humble in Ubuntu 22.04 containers, Gazebo Fortress and CycloneDDS. Fake, Gazebo and physical implementations keep the same external logical contract.

TURAN Robotics is current branding (Engineering the Future of Autonomy); BÖRÜ is historical. The first future physical mission module is ground survey; robot arm/Drone Dock are later ideas, outside current SDP acceptance.
