# System Overview

## Ana Katmanlar

```text
Base Platform -> Autonomy Core -> Intelligence Layer -> Mission Modules
```

### Base Platform

Fiziksel rover altyapısı:

- Paletli hazır kasa.
- Motorlar ve motor sürücüleri.
- Batarya.
- Güç dağıtımı.
- Jetson Orin Nano.
- LiDAR, kamera, IMU, GNSS/RTK ve diğer sensörler.

### Autonomy Core

Rover'ın hareket ve çevre anlayışı:

- ROS2.
- SLAM.
- Mapping.
- Localization.
- Sensor fusion.
- Nav2.
- Path planning.
- Obstacle avoidance.
- Vehicle control.

### Intelligence Layer

AI/perception katmanı:

- Object detection.
- Segmentation.
- Terrain analysis.
- Anomaly detection.
- AI event üretimi.
- Jetson üzerinde ONNX/TensorRT optimizasyonu.

### Mission Modules

Takılabilir görev sistemleri:

- Drone Dock.
- Kumsal Temizleyici.
- Zemin/Tehlikeli Nesne Tarama.
- Robot Kol + Numune Toplama.
- Gelecek modüller.

## Temel Sınır

Rover içi robotik sistem ROS2 ile konuşur. Yer istasyonu ve dış dünya, rover gateway üzerinden MQTT/API yaklaşımıyla konuşur.

