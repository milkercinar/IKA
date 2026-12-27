# Aktif Görev - Ground Station

Status: REVIEW

- Son güncelleme: 2026-12-24
- Ana sorumlu: Zeynep Çakır
- Görev sahibi: Zeynep Çakır
- Çalışan AI/kişi: Zeynep Çakır (öneri, kod, test, kayıt taslakları). Zeynep Mac'te uyguladı.
- Görev kimliği: GS-RTK-PREP-001 (RTK kalitesi ve harita bağı, W12 hazırlığı, TESLIM H5)
- Branch: `feature/gs-rtk-prep`
- Amaç: MQTT 1.3.0 önerisi (`gnss` kalitesi + `navigation_georeference`); Fake Rover `--rtk`; ekranda RTK durumu, haritada RTK halkası ve harita farkı.
- Ortak bileşen: MQTT sözleşmesi (öneri, eklemeli). Rover Core onayı olmadan merge edilmez. HTTP/WS uçlarına yalnız alan eklendi.
- Son doğrulama: 2026-12-22 bulut: validatorlar, backend 279, Fake Rover 55, frontend 153 + build, canlı Fake RTK denemesi. Mac sonuçları PR'da.
- Blokaj notu: Oğuzhan onayı; rover_gateway yayını; uydu resmi için çevrimdışı harita kaynağı kararı.
- Sonraki adım: Oğuzhan onayı -> merge; TURAN uyanınca `turan_day.py`.
