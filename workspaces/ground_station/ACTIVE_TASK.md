# Aktif Görev - Ground Station

Status: REVIEW

- Son güncelleme: 2026-12-03
- Ana sorumlu: Zeynep Çakır
- Görev sahibi: Zeynep Çakır
- Çalışan AI/kişi: Zeynep Çakır (kod, test, kayıt taslakları). Zeynep Mac'te uyguladı.
- Görev kimliği: GS-FAILURE-REASONS-001 (HANDOFF 2026-12-03 "Zeynep, 1" + İlker'in etiket isteği)
- Branch: `feature/gs-failure-reasons`
- Amaç: Başarısız görevin sebebi operatöre Türkçe görünsün; `backpack` sahada "Sırt çantası" yazsın.
- Ortak bileşen: MQTT contract ve HTTP/WS uçları yalnız okunur; değişmedi.
- Son doğrulama: 2026-12-03 backend 219 passed; frontend 128 passed + build (Mac).
- Blokaj notu: Gazebo'da gerçek ulaşılamayan hedef denemesi TURAN uyanınca.
- Sonraki adım: PR incelemesi ve merge; canlı 3B harita (MQTT 1.2.0) ayrı görev.
