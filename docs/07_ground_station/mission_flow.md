# Mission Flow

## Haritadan Hedef Seçme Akışı

```text
UI lat/lon seçer
-> backend mission JSON oluşturur
-> MQTT rover/<id>/command/... topic'ine yollar
-> Jetson Rover Gateway MQTT<->ROS2 bridge görevi ROS2 navigation goal'a çevirir
-> rover telemetriyi ters yönde MQTT ile yollar
-> backend WebSocket ile UI'a verir
```

## Mission JSON

Örnek dosya:

- [../../interfaces/examples/mission_navigate.json](../../interfaces/examples/mission_navigate.json)

## Görev Durumları

Önerilen durumlar:

- `created`
- `sent`
- `accepted`
- `running`
- `paused`
- `completed`
- `failed`
- `cancelled`

Kesin enum listesi TBD.

