# ROS 2 Architecture

ROS 2 Humble with CycloneDDS is the rover-internal backbone. Canonical package boundaries are `rover_description`, `rover_simulation`, `rover_bringup`, `rover_interfaces`, `rover_mock`, `rover_gateway`, `rover_localization`, `rover_navigation`, `rover_perception`, `rover_vehicle`.

Topic/type/frame details are frozen in [ROVER_COMMUNICATION_INTERFACE_V1.md](../10_interfaces_protocols/ROVER_COMMUNICATION_INTERFACE_V1.md) and `compatibility/topic_contract.yaml`.

Use topics for streams, services for bounded requests and actions for long goals. Prefer standard messages and Nav2 actions. TF is `map -> odom -> base_link` with mode-exclusive `map -> odom` ownership and local-EKF `odom -> base_link`. Core mapping includes 3D `/mapping/points`; 2D `/mapping/map` and 2.5D `/mapping/traversability` serve Nav2. `SurveyArea` orchestrates bounded coverage and anomaly keep-out/replan.

Velocity authority is `/cmd_vel_nav` or authorized `/cmd_vel_teleop` -> `twist_mux` -> Velocity Smoother -> Collision Monitor -> final `/cmd_vel` -> `rover_vehicle`. Physical E-stop is separate. Ground Station never depends on raw ROS 2.

Canonical ROS topics are global absolute; launch namespace is unsupported and development isolation uses `ROS_DOMAIN_ID`/`GZ_PARTITION`. On Humble, Collision Monitor ignores stale observation sources. The downstream `rover_vehicle` adapter must fail-safe on stale command or LiDAR before physical motion is permitted.
