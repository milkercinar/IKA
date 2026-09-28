# Real Hardware Migration

## Hedef

Fake data ve Gazebo ile çalışan Ground Station'ın gerçek rover'a minimum değişiklikle bağlanması.

## Geçiş Adımları

1. Fake data publisher.
2. Gazebo bridge.
3. Rover Gateway test.
4. Gerçek Jetson üzerinde gateway.
5. Gerçek telemetri.
6. Gerçek görev komutları.
7. Gerçek video stream.
8. Saha testi.

## Korunacak Sözleşmeler

- Mission JSON.
- Telemetry JSON.
- AI detection/event JSON.
- System status JSON.
- MQTT topic yapısı.

