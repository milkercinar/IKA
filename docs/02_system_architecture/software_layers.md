# Software Layers

## Rover Layer

Rover üzerinde çalışacak temel yazılım bileşenleri:

- Sensor drivers.
- ROS2 transform tree.
- SLAM/mapping.
- Localization.
- Nav2.
- Obstacle avoidance.
- AI/perception nodes.
- Vehicle control nodes.
- Rover Gateway.

## Gateway Layer

Gateway, rover içi ROS2 dünyası ile dış dünya arasında çeviri katmanıdır.

Görevleri:

- MQTT komutlarını ROS2 goal/service/action yapılarına çevirmek.
- ROS2 telemetrisini MQTT mesajlarına çevirmek.
- AI event'lerini dış dünyaya taşımak.
- Sistem durumunu yayınlamak.
- Bağlantı ve hata durumlarını raporlamak.

## Ground Station Layer

Yer istasyonu:

- Harita ve görev UI.
- Backend API.
- WebSocket canlı veri.
- MQTT client.
- Log ve görev geçmişi.
- AI tespit görselleştirme.

## Simulation Layer

Gazebo:

- Robot modeli.
- Sensör simülasyonu.
- Harita ve dünya dosyaları.
- Sanal kamera/LiDAR/IMU/GNSS.
- Otonomi ve Ground Station testleri.

