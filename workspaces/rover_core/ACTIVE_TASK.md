# Aktif Görev - Rover Core

Status: IN_PROGRESS (R12 ikinci dilim: tarama sırasında lokalizasyon kaybı; `origin/develop`a teslimde)

- Son güncelleme: 2026-11-23
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın talebiyle ("Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok"; "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış")
- Görev kimliği: `R12-LOCALIZATION-LOSS-047` (önceki `R12-GATEWAY-RECONNECT-046`)
- Branch: `feature/r12-localization-loss`
- Amaç: GLIM düzeltmeleri kesildiğinde taramanın konumu belirsiz zemini geçerli kanıt saymaması, yerinde beklemesi ve gerekirse anlaşılır gerekçeyle `partial` bitmesi.
- Ortak bileşen: `rover_survey` (`coverage.py`, `survey_node.py`, testler), `rover_navigation` (`lio_map_bridge.py` test kancası `suspend_corrections`), `rover_bringup` (yeni `test_sim_survey_localization.py`). Fake Rover ve Gateway değişmedi.
- Mevcut kontrol noktası: EXP_SURVEY_005 3/3; faults/hazard/survey regresyonu (r12x) eski eşiklerle geçti; normal koşuda en büyük lokalizasyon yaşı 0.10 s, yeni nedenle geçersiz örnek 0.
- Son doğrulama: `rover_survey` 79 birim testi 3 tekrar (temiz konteyner); Gazebo yukarıda; doğrulayıcılar ve yerel CI (teslim öncesi).
- Sahip incelemesi / kararlar açık: düşük batarya politikası (eşik/eylem); İlker'in (a) tespit konteyneri, (c) model dağıtımı; R13/R14 sahip incelemeleri; Fake Rover eşitliği (Zeynep).
- Sonraki adım: R12 LiDAR kaybı senaryosu (simülasyon).
- Çakışma kontrolü: `origin/develop` commit öncesi yeniden kontrol edildi (aşağıdaki teslim).
