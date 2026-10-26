# Aktif Görev - Ortak Entegrasyon

Status: ACTIVE

- Son güncelleme: 2026-10-26
- İnsan sorumlu: Oğuzhan Elmas (PR inceleme ve ortak repo entegrasyonu); ürün alanı sahibi Zeynep Çakır
- Çalışan AI/kişi: Oğuzhan Elmas; Zeynep'in PR #2 kodu/commitleri ona ve Oğuzhan Elmas'a aittir
- Görev kimliği: `GS-PR2-INTEGRATION-017`
- Amaç: Zeynep'in açık `GS-FAKE-001` PR #2'sini güncel `develop` ile çakışmaları çözerek incelemek; Fake Rover v0.1 dilimini doğru sınırla entegre etmek; Ground Station backend/frontend klasör ve uv.lock politikasını netleştirmek.
- Ortak bileşen: `ros2_ws/src/rover_mock/standalone/`, `ground_station/`, Ground Station onboarding/architecture ve shared Git kayıtları; frozen ROS/MQTT/TF şemaları değiştirilmez.
- Planlanan dosyalar: PR #2 kaynak dosyaları/kişisel Zeynep kaydı (korunarak), `ground_station/{backend,frontend}/` iskeleti, ilgili docs/README ve shared/Ground görev kayıtları; Oğuzhan/Zeynep AI_WORKLOG.
- Mevcut kontrol noktası: `origin/develop=d0a6ca0`; PR #2 OPEN, head `dd4c8b7`, GitHub mergeable=CONFLICTING. PR yalnız navigate/stop/return_home + 5 outward topic; survey henüz yok. Orijinal 4 test Mac'te geçmiş, güncel target testleri yeniden gerekli.
- Sonraki adım: PR commitlerini bu entegrasyon branch'ine merge et; kayıt çakışmalarını tarihçeyi koruyarak çöz; güncel testleri çalıştır.
- Engel/TBD: Survey/anomaly/route Fake senaryoları, backend/UI ve Gazebo/Physical parity henüz uygulanmadı; bunlar v0.1 kabulü gibi gösterilmez.
- Çakışma kontrolü: AI workspace ACTIVE fakat dosyalar ayrıdır; Ground workspace local IDLE olsa da açık PR #2'nin Zeynep kodunu koru. Rover Core R2 NEXT.
