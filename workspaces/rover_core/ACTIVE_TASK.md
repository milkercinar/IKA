# Aktif Görev - Rover Core

Status: DONE (MVP R7 tamamlandı, simülasyon)

- Son güncelleme: 2026-11-07
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın talebiyle ("tamam devam edelim ozaman")
- Görev kimliği: `R7-FRESHNESS-INTERLOCK-032` (önceki `R6-MAP-AUDIT-031` `a47c507`)
- Branch: `feature/autonomy-r7-freshness-interlock`
- Amaç: Humble Collision Monitor'ün bayat LiDAR'da fail-open açığını `rover_vehicle` içinde kapatmak: `/cmd_vel` veya `/sensors/lidar/scan` bayatsa aktüatör sıfır, kontrollü devam.
- Ortak bileşen: `rover_vehicle`, `config/simulation/vehicle_model.yaml` (`sim_vehicle_v0.2`), `rover_navigation` (tarama öz-filtresi bileşeni, `scan_projection.launch.py`), `rover_simulation/launch/world.launch.py` (Gazebo kapanışı), `rover_bringup` testleri, `compatibility/{topic_contract,versions,hardware_interfaces}.yaml` (özel ad alanı, durum), `docs/10_interfaces_protocols`, `docs/11_testing`.
- Mevcut kontrol noktası: R7 DONE; R8 NEXT.
- Son doğrulama: Tam colcon suit 103 test, 0 hata, 2 atlanan (İlker'in model dosyası gerektiren testleri). Bileşik filtreyle mapping testi 1472 komutlu örnekte 0 kilit duruşu, rota R6 biçimine döndü, kesinlik 0.998, duyarlılık 0.893; `test_freshness_interlock.py`: eski damgalı taramada Collision Monitor 0.2 m/s geçirirken aktüatör 0, tarama kaybında 0.20-0.26 s, komut kaybında 0.45 s durma; Gazebo sızıntı regresyonu eski launch'la düşüp yenisiyle geçiyor; altı repo validatörü.
- Sonraki adım: MVP R8 — proje Nav2 params dosyası, `safe_navigation.launch.py` + SLAM/EKF, teleop mux, `EXP_NAV_001`; Collision Monitor ayak izi öz-filtre kutusunu kapsamalı.
- Çakışma kontrolü: `origin/develop` `a47c507`'den beri başka değişiklik yok (commit öncesi yeniden kontrol edilecek).
