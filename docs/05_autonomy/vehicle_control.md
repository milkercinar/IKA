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

Only Collision Monitor publishes final `/cmd_vel`. `rover_vehicle` consumes it, applies watchdog and selected-hardware limits, and sends a private driver/MCU-specific output. A valid command timeout produces safe zero/stop behavior. Physical E-stop independently removes/prevents motor energy and never relies on ROS. The project safe launch owns these remaps; direct upstream Nav2 launch usage is prohibited.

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

Simulation initially uses a clearly labeled skid-steer/diff-drive adapter. The physical output message/protocol is not added to the shared contract until exact motor/driver/MCU hardware is selected. Güvenlik limitleri gerçek saha testinden önce electrical owner and controlled bench evidence ile tanımlanmalıdır.
