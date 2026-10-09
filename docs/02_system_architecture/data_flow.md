# Data Flow

## Command

```text
Ground Station UI -> backend validates v1 JSON
-> MQTT rover/{rover_id}/command/navigate
-> Rover Gateway -> Nav2 NavigateToPose action
-> Nav2 controller or recovery behavior -> /cmd_vel_nav
-> twist_mux (Nav2 or authorized local teleop)
-> /cmd_vel_selected -> velocity smoother -> /cmd_vel_smoothed
-> Collision Monitor -> final /cmd_vel -> rover_vehicle adapter
```

`{rover_id}` comes from the selected runtime profile; `01` is the production namespace example, not a development hardcode.

Manual teleop enters only through `/cmd_vel_teleop`; it cannot bypass smoothing/collision monitoring/watchdog. Physical E-stop is a separate electrical path.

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
