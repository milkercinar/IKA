# Aktif Görev - Rover Core

Status: DONE

- Son güncelleme: 2026-10-28
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; kullanıcı talebiyle ("devam edebiliriz")
- Görev kimliği: `R5-LOCAL-EKF-022` (MVP `R5`)
- Amaç: `robot_localization` lokal EKF'nin `odom -> base_link`'in tek yayıncısı olması; `/localization/odometry`; Gazebo gerçek pozuyla karşılaştırma (`EXP_SLAM_002`).
- Ortak bileşen: `rover_localization` (yeni config/launch/test), `rover_simulation` (IMU kovaryans adaptörü, köprü), `rover_bringup` (launch/test), `config/simulation/sensor_models.yaml`.
- Planlanan dosyalar: `ros2_ws/src/rover_localization/{config/local_ekf.yaml,launch/local_ekf.launch.py,test/test_local_ekf_config.py,CMakeLists.txt,package.xml,README.md}`; `ros2_ws/src/rover_simulation/{scripts/sim_imu_adapter.py,test/test_sim_imu_adapter.py,config/gz_bridge.yaml,CMakeLists.txt,package.xml,README.md}`; `ros2_ws/src/rover_bringup/{launch/sim.launch.py,test/test_sim_localization.py,test/test_sim_drive.py,test/test_sim_sensors.py,CMakeLists.txt,package.xml,README.md}`; `config/simulation/sensor_models.yaml`; `interfaces/tests/validate_ros_contract.py`; `DECISIONS.md`; `workspaces/rover_core/experiments/EXP_SLAM_002.md`; dokümanlar; kişi ve workspace kayıtları.
- Mevcut kontrol noktası: R5 DONE. EKF, IMU adaptörü, testler, ADR, EXP kaydı ve dokümanlar tamam.
- Son doğrulama: `ika-dev-sim` 3e939f173857 içinde 10 paket build; tam test suiti iki koşuda yeşil; `EXP_SLAM_002` konum hatası 0.007 m / yaw 0.0001 rad (eşik 0.25 m / 0.10 rad); repo validatörleri geçti.
- Sonraki adım: MVP R6 — 3B haritalama yığını seçim ADR'si ve `map -> odom` sahibi.
- Çakışma kontrolü: Diğer workspace görevleri bu dosyalara dokunmuyor.
