# ROS 2 Architecture

ROS 2 Humble with CycloneDDS is the rover-internal backbone. Canonical package boundaries are `rover_description`, `rover_simulation`, `rover_bringup`, `rover_interfaces`, `rover_mock`, `rover_gateway`, `rover_localization`, `rover_navigation`, `rover_perception`, `rover_vehicle`.

Topic/type/frame details are frozen in [ROVER_COMMUNICATION_INTERFACE_V1.md](../10_interfaces_protocols/ROVER_COMMUNICATION_INTERFACE_V1.md) and `compatibility/topic_contract.yaml`.

Use topics for streams, services for bounded requests and actions for long goals. Prefer standard messages and Nav2 actions. TF is `map -> odom -> base_link` with the five current sensor frames. Ground Station never depends on raw ROS 2.

