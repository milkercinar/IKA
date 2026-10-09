# Nav2 and Waypoint Navigation

## Amaç

Ground Station'dan gelen hedef veya waypoint görevlerinin ROS2 navigation hedeflerine çevrilmesi ve rover'ın güvenli şekilde hedefe gitmesi.

## Akış

```text
Ground Station mission
-> MQTT command
-> Rover Gateway
-> ROS2 navigation goal
-> Nav2 controller or recovery behavior
-> path planning / control
-> /cmd_vel_nav
-> twist_mux (Nav2 vs authorized local teleop)
-> velocity smoother
-> collision monitor
-> final /cmd_vel -> rover_vehicle
```

Humble integration uses `rover_navigation/launch/safe_navigation.launch.py`
with an explicit project-owned `params_file`; upstream example dimensions and
limits are never silently treated as rover tuning.
The upstream `nav2_bringup/navigation_launch.py` is not used directly because
its behavior-server and default smoother remaps can bypass the frozen command
chain. Runtime acceptance checks exact publisher ownership on every command
stage and exactly one publisher on final `/cmd_vel`.

## MVP

- Tek hedef noktaya gitme.
- Görev iptali.
- Görev durumu yayınlama.
- Basit obstacle avoidance.
- Local manual teleop with priority/lock policy and the same safety chain.

## Sonraki Aşama

- Çoklu waypoint.
- Alan tarama.
- Dinamik engel davranışı.
- Görev yeniden planlama.
