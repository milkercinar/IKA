# Aktif Görev - Rover Core

Status: DONE

- Son güncelleme: 2026-10-28
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; kullanıcı talebiyle
- Görev kimliği: `R4-TRACKED-DRIVE-021` (MVP `R4`)
- Amaç: Final `/cmd_vel` -> `rover_vehicle` (watchdog + limit) -> Gazebo TrackedVehicle/TrackController; palet odometrisi `/sensors/odometry/wheel` (TF yok); `/vehicle/status` ve sim `/vehicle/battery`.
- Ortak bileşen: `rover_description` (Gazebo drive etiketleri), `rover_simulation` (köprü), `rover_vehicle` (yeni düğüm), `rover_bringup` (launch/test), `config/simulation/vehicle_model.yaml`.
- Planlanan dosyalar: `config/simulation/vehicle_model.yaml`; `ros2_ws/src/rover_description/urdf/gazebo_drive.xacro`; `ros2_ws/src/rover_simulation/config/gz_bridge.yaml`; `ros2_ws/src/rover_vehicle/{scripts,test,config}/`, `CMakeLists.txt`, `package.xml`, `README.md`; `ros2_ws/src/rover_bringup/{launch/sim.launch.py,test/test_sim_drive.py}`; `docker/Dockerfile.sim` (DART 6.13 build); `DECISIONS.md` (gerçek palet fiziği + /sim/* sim adapter kullanımı); `interfaces/tests/validate_ros_contract.py`; dokümanlar; kişi ve workspace kayıtları.
- Mevcut kontrol noktası: R4 DONE. Gerçek palet fiziği (DART 6.13.2 contact-surface build), `rover_vehicle` Gazebo adapter, sürüş/watchdog testleri, ADR ve dokümanlar tamam.
- Son doğrulama: Yeni `ika-dev-sim` 3e939f173857 içinde 10 paket build; bütün testler 51/51 iki koşuda yeşil; resmi Fortress paletli örneği önce hareketsiz, yamalı DART ile hareketli; repo validatörleri geçti.
- Sonraki adım: MVP R5 — lokal EKF (`odom -> base_link`).
- Çakışma kontrolü: Diğer workspace görevleri bu dosyalara dokunmuyor.
