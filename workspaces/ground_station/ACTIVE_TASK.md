# Aktif Görev - Ground Station

Status: REVIEW

- Son güncelleme: 2026-12-17
- Ana sorumlu: Zeynep Çakır
- Görev sahibi: Zeynep Çakır
- Çalışan AI/kişi: Zeynep Çakır (kod, test, kayıt taslakları). Zeynep Mac'te uyguladı.
- Görev kimliği: GS-FAKE-SCENARIOS-002 (GROUND_SURVEY_UI.md "Fake Rover Scenarios")
- Branch: `feature/gs-fake-scenarios`
- Amaç: Fake Rover'a eksik üç tarama senaryosu (gürültülü/çift mesaj, bozuk dedektör, konum kaybı); sağlık kodları ekranda Türkçe.
- Ortak bileşen: MQTT contract ve şemalar değişmedi; HTTP/WS uçları değişmedi.
- Son doğrulama: 2026-12-17 Fake Rover 50, frontend 146 + build, backend 261 passed (bulut). Mac sonuçları PR'da.
- Blokaj notu: Yok (Gazebo bu senaryoları üretmiyor).
- Sonraki adım: PR merge; 3B görünümde tarama alanı çizme.
