# Aktif Görev - Rover Core

Status: IN_PROGRESS (R12: `sim-v0.1` ilk tam kabul koşusu ve analiz; `origin/develop`a teslimde)

- Son güncelleme: 2026-11-24
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın talebiyle ("Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok"; "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış")
- Görev kimliği: `R12-ACCEPTANCE-049` (önceki `R12-SENSOR-LOSS-048`, `origin/develop` `d5fdf94`)
- Branch: `feature/r12-lidar-loss`
- Amaç: kabul betiğini konteynerde doğrulamak, `sim-v0.1` kontrol listesinin ilk tam Gazebo koşusunu almak, LiDAR dönüşü sonrası poz hatasını analiz etmek, düşük batarya seçeneklerini sahibine sunmak.
- Ortak bileşen: `scripts/run_sim_acceptance.sh`, `docs/11_testing/SIM_V0_1_RELEASE_CHECKLIST.md`, `rover_survey` (`survey_node.py` hedef sayacı etiketi, `test_detector_watch.py`), `DECISIONS.md` (Proposed ADR). Sözleşmeler, Gateway ve Fake Rover değişmedi.
- Mevcut kontrol noktası: EXP_RELEASE_001 16/16 PASSED (`e2c1ca1`, 8 627 s); duman paketi 8/8; poz analizi 3 koşu (hata harita çerçevesi açılış dönüklüğünden).
- Son doğrulama: `colcon test --packages-skip rover_bringup` 235 test 0 hata; `rover_survey` 82 test 3 tekrar; doğrulayıcılar ve yerel CI (teslim öncesi).
- Sahip incelemesi / kararlar açık: düşük batarya seçeneği (Proposed ADR, öneri B); `sim-v0.1` aday commit ve terfi; İlker'in (a) tespit konteyneri, (c) model dağıtımı; R13/R14 sahip incelemeleri; Fake Rover eşitliği (Zeynep).
- Sonraki adım: Oğuzhan'ın kararlarını beklerken yeni kanıt ve kod incelemesi.
- Çakışma kontrolü: `origin/develop` commit öncesi yeniden kontrol edildi (aşağıdaki teslim).
