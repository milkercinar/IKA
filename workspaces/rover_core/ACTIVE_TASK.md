# Aktif Görev - Rover Core

Status: IN_PROGRESS (MVP R9 simülasyonda DONE, `origin/develop`a teslimde; R13 harita arşivi Gazebo'da doğrulandı; sırada R15 renkli bulut açılış argümanı, ardından R12 broker yeniden bağlanma)

- Son güncelleme: 2026-11-23
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın talebiyle ("Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok"; "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış")
- Görev kimliği: `R9-GATEWAY-044` (önceki `R14-HAZARD-SLICE1-043`)
- Branch: `feature/gateway-r9-anomalies`
- Amaç: Ground Station'ın Gazebo rover'ında alan taramasını MQTT sözleşmesiyle uçtan uca yürütmesi (komut → durum → rota → şüpheli belirtiler); görev başına harita arşivinin Gazebo'da doğrulanması.
- Ortak bileşen: `rover_gateway` (anomali köprüsü, komut örnekleri), `rover_survey` (harita arşivi), `rover_bringup` (yeni `test_sim_gateway_survey.py`), `scripts/mvp_plan.py` (durum hücresi sıkılığı).
- Mevcut kontrol noktası: Gazebo zinciri 9/9 (EXP_HAZARD_001 arşivli 3/3, EXP_SURVEY_001/003 4/4, EXP_SURVEY_004 2/2); EXP_GATEWAY_001 3/3.
- Son doğrulama: Yukarıdaki Gazebo kabulü; konteynerde `rover_survey` 78, `rover_gateway` 34 birim testi (3 tekrar); doğrulayıcılar ve yerel CI adımları (teslim öncesi).
- Sahip incelemesi açık (R14'ten devam): (1) şerit ucu dönüşleri ve sonda yaklaşmaları poligon dışında; (2) kendi izinden geri gitme; (3) bölge payından yaklaşma zemininde kaçış; (4) alan içinde bölge olan her tarama madde 7 ile `partial`; (5) sürdürülen şeridin yeni ucu poligon içindeyse taranmamış hücrede dönüş. Yeni: R14 durumu `BLOCKED` (kalan madde 4 B4'e bağlı; tek `IN_PROGRESS` kuralı).
- Sonraki adım: R15 dalı (`feature/r15-colorized-bringup`): `sim.launch.py colorized_points:=true`, EXP_COLOR_001 3 tekrar, develop'a teslim.
- Çakışma kontrolü: `origin/develop` commit öncesi yeniden kontrol edildi (aşağıdaki teslim).
