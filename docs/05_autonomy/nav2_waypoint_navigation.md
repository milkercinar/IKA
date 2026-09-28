# Nav2 and Waypoint Navigation

## Amaç

Ground Station'dan gelen hedef veya waypoint görevlerinin ROS2 navigation hedeflerine çevrilmesi ve rover'ın güvenli şekilde hedefe gitmesi.

## Akış

```text
Ground Station mission
-> MQTT command
-> Rover Gateway
-> ROS2 navigation goal
-> Nav2
-> path planning / control
-> vehicle command
```

## MVP

- Tek hedef noktaya gitme.
- Görev iptali.
- Görev durumu yayınlama.
- Basit obstacle avoidance.

## Sonraki Aşama

- Çoklu waypoint.
- Alan tarama.
- Dinamik engel davranışı.
- Görev yeniden planlama.

