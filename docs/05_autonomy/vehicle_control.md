# Vehicle Control

## Amaç

Navigation katmanından gelen hareket isteklerini paletli platformun motor sürücülerine uygun komutlara çevirmek.

## Frozen Software Command Path

```text
Nav2 controller + behaviors -> /cmd_vel_nav --\
                                                  twist_mux -> /cmd_vel_selected
Authorized teleop ----------> /cmd_vel_teleop --/              -> velocity smoother
                                                                  -> /cmd_vel_smoothed
                                                                  -> collision monitor
                                                                  -> /cmd_vel
                                                                  -> rover_vehicle watchdog/adapter
```

Only Collision Monitor publishes final `/cmd_vel`. `rover_vehicle` consumes it, applies independent freshness interlocks and selected-hardware limits, then sends a private driver/MCU-specific output. Physical E-stop independently removes/prevents motor energy and never relies on ROS. The project safe launch owns these remaps; direct upstream Nav2 launch usage is prohibited.

### Humble stale-sensor boundary

ROS 2 Humble Collision Monitor's `source_timeout` rejects and ignores stale observation data; it does not guarantee a zero command. With no valid obstacle points, the requested command can pass through. For this reason:

- `rover_vehicle` must block nonzero private actuation when final `/cmd_vel` is stale.
- `rover_vehicle` must also block nonzero private actuation when canonical `/sensors/lidar/scan` is missing, stale or invalid.
- Exact timeout values are TBD until sensor rate, transport, compute load and stopping tests are known; no guessed physical value is frozen.
- Collision Monitor, these software interlocks and the physical E-stop are separate layers; none substitutes for the others.

The Humble behavior is recorded from the official `nav2_collision_monitor` source and must be regression-tested in the selected binary image before physical motion is enabled.

## Çıktılar

- Motor driver/MCU-specific command behind the private adapter boundary.
- Encoder feedback.
- Vehicle status.

## Açık Kararlar

- Motor sürücü kontrol protokolü: TBD.
- Encoder veri arayüzü: TBD.
- MCU gerekip gerekmediği: TBD.
- Motor komut limitleri: TBD.
- Mux priority/lock timing and measured watchdog/deceleration values: TBD until controlled tests.
- Command and LiDAR freshness timeout/stop implementation: done in simulation (MVP R7, ADR 2026-11-07; sim 0.5 s command / 0.3 s scan stamp age, ramped resume); physical values TBD and physical actuation blocked until bench-validated.

Simulation uses a clearly labeled adapter onto Gazebo Fortress `TrackedVehicle`/`TrackController` (tracked locomotion, no wheeled approximation). Implemented in R4 (2026-10-28): `rover_vehicle` (`ros2_ws/src/rover_vehicle/`) clamps the final `/cmd_vel` to `config/simulation/vehicle_model.yaml` limits, zeroes the actuator command after `watchdog.command_timeout_s`, drives Gazebo through the private `/sim/vehicle/cmd_vel` bridge and republishes track odometry as `/sensors/odometry/wheel` (no TF). Real track physics needs the contact-surface DART build in `docker/Dockerfile.sim` (ADR 2026-10-28). The physical output message/protocol is not added to the shared contract until exact motor/driver/MCU hardware is selected. Güvenlik limitleri gerçek saha testinden önce Nisa'nın electrical review'u and controlled bench evidence ile tanımlanmalıdır.
