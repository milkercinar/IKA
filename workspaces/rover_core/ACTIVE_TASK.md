# Aktif Görev - Rover Core

Status: IN_PROGRESS (R12: sağlayıcı eşitliği EXP_GCS_003 ve Gateway erken durdurma düzeltmesi; `origin/develop`a teslimde)

- Son güncelleme: 2026-11-24
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın talebiyle ("Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok"; "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış")
- Görev kimliği: `R12-GCS-PARITY-052` (önceki `R12-GCS-NAV-051`, `origin/develop` `9253a7d`)
- Branch: `feature/r12-lidar-loss`
- Amaç: aynı backend'in Fake Rover ve Gazebo Gateway'le aynı davrandığını sınamak; bulunan Gateway kusurunu düzeltmek.
- Ortak bileşen: `rover_gateway` (`commands.py`, `telemetry_node.py`, testler), `scripts/gcs_backend_drive.py`. Backend ve Fake Rover (Zeynep) değişmedi.
- Mevcut kontrol noktası: EXP_GCS_003 Gazebo z4–z6 3/3 (düzeltme sonrası); Fake tarafı Zeynep'in düzeltmesini bekliyor.
- Son doğrulama: `rover_gateway` 42 test 3 tekrar; Gazebo regresyonu EXP_GATEWAY_003 ve EXP_GATEWAY_001 PASSED; doğrulayıcılar ve yerel CI (teslim öncesi).
- Sahip incelemesi / kararlar açık: düşük batarya (Oğuzhan: C + A'nın uyarısı, uygulama sırada); `sim-v0.1` aday commit ve terfi; R13/R14 sahip incelemeleri; Fake Rover düzeltmeleri (Zeynep).
- Sonraki adım: R11 algılama kararlarının uygulanması (`R11-PERCEPTION-BRINGUP-053`, ayrı dal), sonra düşük batarya.
- Çakışma kontrolü: `origin/develop` commit öncesi yeniden kontrol edildi (aşağıdaki teslim).
