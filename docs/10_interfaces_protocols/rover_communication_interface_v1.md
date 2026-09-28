# Rover Communication Interface v1

Status: Draft

Bu doküman rover, Ground Station, Gazebo ve AI pipeline arasında korunması gereken ilk iletişim sözleşmesini tanımlar.

## Prensipler

- ROS2 rover iç dili.
- MQTT/API rover dış dünya dili.
- Video MQTT üzerinden taşınmaz; WebRTC veya RTSP kullanılır.
- Fake data, Gazebo ve gerçek rover aynı mesaj mantığını paylaşmalıdır.
- Kesinleşmeyen alanlar `TBD` olarak kalmalıdır.

## Rover ID

Örnek:

```text
rover/ika-001/...
```

Kesin rover id standardı TBD.

## MQTT Topic Taslağı

### Command

```text
rover/<rover_id>/command/mission
rover/<rover_id>/command/navigation
rover/<rover_id>/command/vehicle
rover/<rover_id>/command/module
rover/<rover_id>/command/system
```

### Telemetry

```text
rover/<rover_id>/telemetry/state
rover/<rover_id>/telemetry/pose
rover/<rover_id>/telemetry/battery
rover/<rover_id>/telemetry/health
rover/<rover_id>/telemetry/mission
```

### AI / Events

```text
rover/<rover_id>/ai/detections
rover/<rover_id>/ai/events
rover/<rover_id>/events/system
rover/<rover_id>/events/safety
```

### Modules

```text
rover/<rover_id>/modules/status
rover/<rover_id>/modules/<module_id>/status
rover/<rover_id>/modules/<module_id>/command
```

## ROS2 Topic Taslağı

Kesin topic isimleri TBD. Başlangıç alanları:

```text
/sensors/lidar/points
/sensors/camera/image_raw
/sensors/imu
/sensors/gnss/fix
/localization/pose
/navigation/goal
/navigation/status
/vehicle/cmd_vel
/vehicle/status
/ai/detections
/ai/events
/system/health
/modules/status
```

## Mesaj Türleri

### Mission Navigate

Örnek JSON:

- [../../interfaces/examples/mission_navigate.json](../../interfaces/examples/mission_navigate.json)

Zorunlu alanlar draft:

- `schema_version`
- `mission_id`
- `rover_id`
- `type`
- `created_at`
- `target`
- `constraints`

### Telemetry

Örnek JSON:

- [../../interfaces/examples/telemetry.json](../../interfaces/examples/telemetry.json)

Beklenen alanlar:

- `schema_version`
- `rover_id`
- `timestamp`
- `pose`
- `battery`
- `mission`
- `system`

### AI Detection

Örnek JSON:

- [../../interfaces/examples/ai_detection.json](../../interfaces/examples/ai_detection.json)

Beklenen alanlar:

- `schema_version`
- `rover_id`
- `timestamp`
- `source`
- `detections`

## Video

Video stream için MQTT kullanılmaz.

Seçenekler:

- WebRTC.
- RTSP.

Kesin karar TBD.

## Gateway Sorumlulukları

Rover Gateway:

- MQTT command -> ROS2 goal/service/action.
- ROS2 telemetry -> MQTT telemetry.
- ROS2 AI output -> MQTT AI event.
- ROS2 system health -> MQTT health.
- Bağlantı hatalarını raporlar.

## Versioning

Schema değişiklikleri `schema_version` ile izlenmelidir.

Interface kırıcı değişikliklerde:

- Bu doküman güncellenir.
- `interfaces/examples/` örnekleri güncellenir.
- Ground Station ve Rover Gateway birlikte test edilir.

