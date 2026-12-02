# Aktif Görev - Ground Station

Status: REVIEW

- Son güncelleme: 2026-12-03
- Ana sorumlu: Zeynep Çakır
- Görev sahibi: Zeynep Çakır
- Çalışan AI/kişi: Zeynep Çakır (kod, test, kayıt taslakları). Zeynep Mac'te uyguladı ve ekranı kontrol etti.
- Görev kimliği: GS-OPS-LAYOUT-FIX-001 (dondurma sonrası görünüm hatası düzeltmesi)
- Branch: `feature/gs-ops-layout-fix`
- Amaç: Operasyon ekranı laptopta pencereye sığsın; 3B harita ortada, 2B harita kutuyu doldursun, sekmeler tek satır, Gateway etiketi anlaşılır olsun.
- Ortak bileşen: MQTT contract ve HTTP/WS uçları yalnız okunur; değişmedi.
- Son doğrulama: 2026-12-03 frontend 111 passed + build (Mac).
- Blokaj notu: Gazebo tekrarı TURAN uyanınca.
- Sonraki adım: PR incelemesi ve merge; W11 fiziksel Gateway değerleri gelince `gateway_check.py check`.
