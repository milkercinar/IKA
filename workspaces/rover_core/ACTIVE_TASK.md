# Aktif Görev - Rover Core

Status: IN_PROGRESS (R12 üçüncü dilim: LiDAR kaybı ve dedektör sessizliği; `origin/develop`a teslimde)

- Son güncelleme: 2026-11-24
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın talebiyle ("Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok"; "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış")
- Görev kimliği: `R12-SENSOR-LOSS-048` (önceki `R12-LOCALIZATION-LOSS-047`)
- Branch: `feature/r12-lidar-loss`
- Amaç: LiDAR bulutu kesildiğinde ve dedektör hiç okuma göndermediğinde taramanın yerinde beklemesi, kanıtsız zemini geçerli saymaması, sensör dönünce sürmesi, dönmezse anlaşılır gerekçeyle `partial` bitmesi; `sim-v0.1` kontrol listesi taslağı.
- Ortak bileşen: `rover_simulation` (yeni `sim_sensor_fault_gate.py`, `world.launch.py lidar_fault_gate`, sentetik dedektör `force_silent`), `rover_survey` (`survey_node.py` sessizlik bekçisi, `survey_simulation.yaml` `detector_watch.silence_s`), `rover_bringup` (`sim.launch.py` argümanı, yeni `test_sim_survey_lidar.py` ve `test_sim_survey_detector_silence.py`), `scripts/run_sim_acceptance.sh`, `docs/11_testing/SIM_V0_1_RELEASE_CHECKLIST.md`. Fake Rover ve Gateway değişmedi.
- Mevcut kontrol noktası: EXP_SURVEY_006 3/3 (r12d1 sessizlik düzeltmesinden önceki kodla, r12d2–3 son kodla), EXP_SURVEY_007 3/3; faults/hazard/survey regresyonu (r12y) geçti, bu günlüklerde "detector silent" 0; EXP_SURVEY_005 r12y regresyonu geçti.
- Son doğrulama: `rover_survey` 82 ve `rover_simulation` 21 birim testi 3 tekrar; Gazebo yukarıda; doğrulayıcılar ve yerel CI (teslim öncesi).
- Sahip incelemesi / kararlar açık: düşük batarya politikası (eşik/eylem); İlker'in (a) tespit konteyneri, (c) model dağıtımı; R13/R14 sahip incelemeleri; Fake Rover eşitliği (Zeynep); `sim-v0.1` aday commit ve terfi kararı.
- Sonraki adım: kabul betiğini konteynerde duman paketiyle doğrulamak; LiDAR dönüşü sonrası poz oturma payını analiz etmek.
- Çakışma kontrolü: `origin/develop` commit öncesi yeniden kontrol edildi (aşağıdaki teslim).
