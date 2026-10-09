# rover_gateway

ROS 2 to MQTT/API boundary; remote clients never require raw DDS.

Status: skeleton. Implement only against the canonical Interface v1 and Architecture Freeze v0.1. Environment-specific adapters may differ; public topic/frame/Gateway semantics may not. Unknown hardware parameters remain TBD.

Frozen v1 implementation baseline is Python 3.10 with `rclpy`, `paho-mqtt` and executable JSON Schema validation. The Gateway carries bounded mission/state/detection messages only; raw LiDAR and video do not cross MQTT. This package is an `ament_python` skeleton; no runtime node has been implemented or tested yet.

Pose policy: continuously publish validated `local_map` pose while localization is active. WGS84 output remains disabled until GNSS/RTK model, quality and georeference policy are accepted; enabling it later must preserve explicit `coordinate_system` separation.
