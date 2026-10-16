# rover_gateway

Contract 1.2/registry 1.1 adds `SurveyArea` translation and bounded survey status/anomaly/route messages. The Gateway validates/deduplicates MQTT, calls the internal action and bridges only bounded state/events. Raw detector packets, 3D point clouds and video do not travel over MQTT. Vendor detector protocol stays inside the rover adapter.

ROS 2 to MQTT/API boundary; remote clients never require raw DDS.

Status: skeleton. Implement only against the canonical Interface v1 and Architecture Freeze v0.1. Environment-specific adapters may differ; public topic/frame/Gateway semantics may not. Unknown hardware parameters remain TBD.

Frozen v1 implementation baseline is Python 3.10 with `rclpy`, `paho-mqtt` and executable JSON Schema validation. The Gateway carries bounded mission/state/detection messages only; raw LiDAR and video do not cross MQTT. This package is an `ament_python` skeleton; no runtime node has been implemented or tested yet.

Pose policy: continuously publish validated `local_map` pose while localization is active. WGS84 output remains disabled until GNSS/RTK model, quality and georeference policy are accepted; enabling it later must preserve explicit `coordinate_system` separation.
