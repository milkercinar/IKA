# Aktif Görev - Rover Core

Status: IN_PROGRESS (R12: Ground Station backend uçtan uca sınaması EXP_GCS_001; `origin/develop`a teslimde)

- Son güncelleme: 2026-11-24
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın talebiyle ("Ben gelene kadar durma, testler yap projeyi ilerlet ... Benim onayımı almana gerek yok"; "perşembe sabaha kadar durmadan test yapıp analiz edip projeyi en iyi seviyeye getirmeye çalış")
- Görev kimliği: `R12-GCS-E2E-050` (önceki `R12-ACCEPTANCE-049`, `origin/develop` `ab52b1a`)
- Branch: `feature/r12-lidar-loss`
- Amaç: test planının uçtan uca ölçütünü tarayıcısız sınamak: HTTP → Zeynep'in backend'i → MQTT → Gateway → Gazebo → backend.
- Ortak bileşen: `rover_bringup/test/test_sim_ground_station_backend.py` (yeni, CMake'e kayıtlı değil), `scripts/run_sim_acceptance.sh` (`BROKER_EXTRA`), kontrol listesi. Backend (Zeynep), Gateway, sözleşmeler değişmedi.
- Mevcut kontrol noktası: EXP_GCS_001 3/3 PASSED; önceki EXP_RELEASE_001 16/16.
- Son doğrulama: backend testleri konteynerde 42 geçti / 2 atlandı; EXP_GCS_001 3/3; doğrulayıcılar ve yerel CI (teslim öncesi).
- Sahip incelemesi / kararlar açık: düşük batarya seçeneği (Proposed ADR, öneri B); `sim-v0.1` aday commit ve terfi; İlker'in (a) tespit konteyneri, (c) model dağıtımı; R13/R14 sahip incelemeleri; Fake Rover eşitliği (Zeynep).
- Sonraki adım: Oğuzhan'ın kararlarını beklerken `navigate`/`return_home` yollarını aynı düzenekte sınamak.
- Çakışma kontrolü: `origin/develop` commit öncesi yeniden kontrol edildi (aşağıdaki teslim).
