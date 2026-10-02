# Data Flow

## Command

```text
Ground Station UI -> backend validates v1 JSON
-> MQTT rover/{rover_id}/command/navigate
-> Rover Gateway -> Nav2 NavigateToPose action
-> safe /cmd_vel path -> vehicle adapter
```

`{rover_id}` comes from the selected runtime profile; `01` is the production namespace example, not a development hardcode.

## Telemetry

```text
ROS 2 localization/vehicle/perception
-> Rover Gateway -> MQTT
-> backend -> WebSocket -> UI
```

## Video

Front-camera video travels over WebRTC/RTSP, not MQTT. Perception consumes the canonical ROS camera topics.

## Network Boundary

DDS stays inside rover/dev LAN. Tailscale carries private Gateway/API/SSH access. Fake, Gazebo and Physical sources do not change outward schemas.
