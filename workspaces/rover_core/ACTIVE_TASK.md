# Aktif Görev - Rover Core

Status: DONE

- Son güncelleme: 2026-10-29
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; kullanıcı talebiyle ("dediğin düzeltmeleri yapalım ... şu ana kadar yapılmış her şeyi test edip sağlam temel üzerinden devam edelim")
- Görev kimliği: `SIM-MANUAL-CHECKS-023` (R1-R5 sağlamlaştırma; yeni MVP değil)
- Amaç: R1-R5'in Gazebo'da elle/gözle kontrolü için RViz görünümü, canlı EKF hata aracı ve kontrol listesi; eski dokümandaki launch yer tutucusunu kaldırmak; tam test suitini yeniden koşmak.
- Ortak bileşen: `rover_bringup` (rviz, launch argümanı, değerlendirme aracı), `docs/11_testing`, `docs/08_simulation_gazebo/setup_and_usage.md`.
- Planlanan dosyalar: `ros2_ws/src/rover_bringup/{rviz/sim.rviz,scripts/localization_error_monitor.py,launch/sim.launch.py,CMakeLists.txt,package.xml,README.md}`; `docs/11_testing/{SIM_MANUAL_CHECKLIST.md,README.md}`; `docs/08_simulation_gazebo/setup_and_usage.md`; `workspaces/rover_core/experiments/EXP_SLAM_002.md`; kişi ve workspace kayıtları.
- Mevcut kontrol noktası: Araçlar ve kontrol listesi hazır; GUI'de RViz/Gazebo açıldı ve izleme aracı denendi. Oğuzhan'ın elle kontrolleri bekleniyor.
- Son doğrulama: GUI'de bütün düğümler ayakta, RViz Global Status OK; topic hızları ölçüldü (LiDAR ~10, IMU ~100, GNSS 5, kamera ~15, palet odometrisi ~28-30, EKF ~30, dedektör ~10 Hz); tam suit 62/62 yeşil.
- Sonraki adım: Oğuzhan `docs/11_testing/SIM_MANUAL_CHECKLIST.md` maddelerini sürerek kontrol eder; ardından MVP R6.
- Çakışma kontrolü: Diğer workspace görevleri bu dosyalara dokunmuyor.
