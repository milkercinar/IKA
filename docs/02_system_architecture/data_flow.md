# Data Flow

## Genel Akış

```text
Sensors
-> ROS2/Jetson
-> SLAM/localization/navigation
-> AI/perception
-> vehicle control
-> Rover Gateway
-> MQTT/4G
-> Ground Station
```

## Komut Akışı

```text
Ground Station UI
-> Backend mission JSON
-> MQTT command topic
-> Rover Gateway
-> ROS2 navigation/action/service
-> Autonomy Core
-> Vehicle Control
```

## Telemetri Akışı

```text
Sensors / ROS2 nodes
-> Rover Gateway
-> MQTT telemetry topics
-> Ground Station backend
-> WebSocket
-> UI
```

## AI Event Akışı

```text
Camera/LiDAR/simulated sensor
-> AI inference node
-> ROS2 /ai/... topic
-> Rover Gateway
-> MQTT ai/event topics
-> Ground Station
-> Map marker / alert / log
```

## Video Akışı

Video için MQTT kullanılmamalıdır.

Değerlendirilecek seçenekler:

- WebRTC.
- RTSP.

Kesin seçim: TBD / Need decision.

