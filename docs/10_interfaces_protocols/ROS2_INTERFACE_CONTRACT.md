# ROS 2 Interface Contract

The authoritative names and types are in [ROVER_COMMUNICATION_INTERFACE_V1.md](ROVER_COMMUNICATION_INTERFACE_V1.md) and machine-readable [topic_contract.yaml](../../compatibility/topic_contract.yaml).

Rules:

- Topics: continuous sensor/state/detection streams.
- Services: bounded request/response such as save-map or fault reset.
- Actions: navigation and other long-running goals.
- Nav2 actions are preferred over invented navigation topics.
- `/cmd_vel` is exactly `geometry_msgs/msg/Twist`; `/navigation/status` is `action_msgs/msg/GoalStatusArray`; `/vehicle/status` is `diagnostic_msgs/msg/DiagnosticArray` in v1.
- Standard ROS messages are preferred; custom messages require ADR.
- Gazebo Fortress plugins and physical drivers normalize their sources to the same canonical ROS 2 topics. The Ground Station Fake Rover emulates the MQTT/Gateway boundary and does not require ROS; all three modes still share the outward MQTT/schema contract.
- Sensor Data QoS is used for high-rate sensor streams; reliable/transient choices must follow [qos_profiles.yaml](../../compatibility/qos_profiles.yaml).
- No node may publish an alternate alias as a second de facto contract without an ADR and deprecation plan.
