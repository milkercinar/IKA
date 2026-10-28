# Aktif Görev - Rover Core

Status: DONE

- Son güncelleme: 2026-10-28
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; kullanıcı talebiyle
- Görev kimliği: `R3-SIM-SENSORS-020` (MVP `R3`)
- Amaç: Simüle LiDAR/IMU/GNSS/ön kamera ve sentetik zemin dedektörünün canonical topic, tip, frame ve QoS ile yayınlanması; alias topic olmaması; otomatik test.
- Ortak bileşen: `rover_description` (Gazebo sensör etiketleri), `rover_simulation` (dünya sistemleri, köprü, sentetik dedektör), `rover_bringup` (launch/test), sim konfigürasyonları.
- Planlanan dosyalar: `config/simulation/sensor_models.yaml` (yeni), `ros2_ws/src/rover_description/urdf/gazebo_sensors.xacro` (yeni) ve CMake; `ros2_ws/src/rover_simulation/{worlds,launch,config,scripts}/`; `ros2_ws/src/rover_bringup/{launch,test}/`; `DECISIONS.md` (sim-private ground-truth kanalı); `docs/08_simulation_gazebo/{SYNTHETIC_GROUND_DETECTOR,simulated_sensors}.md`; README'ler; kişi ve workspace kayıtları.
- Mevcut kontrol noktası: R3 DONE. Sensörler, köprü, sentetik dedektör, testler, ADR ve dokümanlar tamam; değerler simulation-only (`sensor_models.yaml`, `synthetic_ground_targets.yaml`).
- Son doğrulama: `ika-dev-sim` (665de0db0852) içinde 10 paket build; `rover_description` 14, `rover_simulation` 6, `rover_bringup` R2 5+1 ve R3 7 test — toplam 37/37 iki koşuda yeşil; elle QoS/GNSS/dedektör doğrulamaları; repo validatörleri ve georeferans sapma negatif testi geçti.
- Sonraki adım: MVP R4 — palet sürüşü, odometri ve `rover_vehicle` adapter.
- Çakışma kontrolü: Diğer workspace görevleri bu dosyalara dokunmuyor.
