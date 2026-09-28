# Integration Test Plan

## Amaç

Alt sistemlerin birlikte çalıştığını doğrulamak.

## Entegrasyon Çiftleri

- Ground Station backend <-> MQTT broker.
- MQTT broker <-> Rover Gateway.
- Rover Gateway <-> ROS2 navigation.
- ROS2 sensor drivers <-> SLAM/localization.
- AI node <-> ROS2 camera topic.
- AI output <-> Ground Station map/log.
- Vehicle control <-> motor driver.

## Test Kayıtları

Her test için:

- Tarih.
- Test eden.
- Ortam.
- Kullanılan config.
- Beklenen sonuç.
- Gerçek sonuç.
- Log/ekran kaydı.
- Sonraki aksiyon.

Ortak entegrasyon testinden önce `workspaces/_shared/ACTIVE_TASK.md` içinde koordinatör, katılımcılar, test senaryosu, interface sürümü ve dokunulacak dosyalar belirtilmelidir. Test bittikten sonra ortak günlük ve katılan her teknik bölümün günlüğü güncellenmelidir.
