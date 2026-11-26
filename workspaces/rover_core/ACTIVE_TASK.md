# Aktif Görev - Rover Core

Status: IN_PROGRESS (batarya geri dönüşü denemesi kaydı; `origin/develop`a teslimde)

- Son güncelleme: 2026-11-24
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın yetkisiyle ("Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok"; "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış") ve İlker'in isteğiyle (`perception_pythonpath()` kaldırılması)
- Görev kimliği: `R12-RETREAT-REVERSE-056` (önceki `R12-GLIM-HEADING-055`, `origin/develop` `0b00ffe`)
- Branch: `feature/r12-retreat-reverse`
- Amaç: İlker'in düzeltmesinden sonra açılıştaki geçici `PYTHONPATH`'i kaldırmak. Tekrarda bulunan harita yön hatasını (GLIM `LOOSE` açılışı) gidermek ve testle korumak.
- Ortak bileşen: `rover_bringup` (`sim.launch.py`, `test_sim_colorized_points.py`), `rover_navigation` (`config/glim/config_odometry_cpu.json`, README), DECISIONS ADR. ROS/MQTT sözleşmesi değişmedi.
- Mevcut kontrol noktası: "önce izde geri git" denemesi olumsuz (EXP_SURVEY_008 Revizyon c), kod geri alındı. Önceki: EXP_SLAM_004 6/6; EXP_RELEASE_002 17/18 (tek düşüş `ros_gz` köprüsü kapanış çökmesi; `test_sim_mapping` yinelemede 3/3).
- Son doğrulama: doğrulayıcılar ve yerel CI (teslim öncesi).
- Sahip incelemesi / kararlar açık: GLIM `NAIVE` ADR'si (Oğuzhan incelemesi; fiziksel açılışta araç 3 s durmalı); `sim-v0.1` aday commit ve terfi; gerçek batarya eşikleri; Fake Rover batarya eşitliği ve kusuru (Zeynep); İlker'in çeviri PR'ı; host saati.
- Sonraki adım: Oğuzhan'ın `sim-v0.1` aday kararı; bu arada R11 Gateway bağlantısı için İlker'in çeviri PR'ı beklenir.
- Çakışma kontrolü: `origin/develop` commit öncesi yeniden kontrol edildi (aşağıdaki teslim).
