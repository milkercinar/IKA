# Aktif Görev - Ground Station

Status: REVIEW

- Son güncelleme: 2026-12-02
- Ana sorumlu: Zeynep Çakır
- Görev sahibi: Zeynep Çakır
- Çalışan AI/kişi: Zeynep Çakır (kod, ölçüm aracı, test, kayıt taslakları). Zeynep Mac'te uyguladı ve EXP_GCS_006'yı koşturdu.
- Görev kimliği: GS-E2E-DEMO-001 (W09)
- Branch: `feature/gs-e2e-demo`
- Amaç: Uçtan uca simülasyon demosunu, kullanıcı hata durumlarını ve video taşımasını tek araçla (`ground_station/tools/gs_e2e_check.py`) doğrulamak; bulunan açıkları kapatmak.
- Ortak bileşen: MQTT contract yalnız okunur; değişmedi. Fake kamera (rover_mock) SIGTERM düzeltmesi.
- Son doğrulama: 2026-12-02 backend 159 passed, Fake Rover 34 test (A'da geçti), frontend  + build. EXP_GCS_006: 46/46 kontrol geçti (uçtan uca demo 12/12, kullanıcı hataları 12/12, rover kesintisi 5/5, broker kesintisi 7/7, video 10/10).
- Blokaj notu: Gazebo koşusu TURAN uyanınca; Gazebo kamera RTSP yayıncısı Rover Core'da.
- Sonraki adım: PR incelemesi ve merge; W10 fiziksel Gateway endpoint konfigürasyonu.
