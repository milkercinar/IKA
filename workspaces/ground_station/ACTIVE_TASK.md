# Aktif Görev - Ground Station

Status: REVIEW

- Son güncelleme: 2026-12-01
- Ana sorumlu: Zeynep Çakır
- Görev sahibi: Zeynep Çakır
- Çalışan AI/kişi: Zeynep Çakır (kod, test, kayıt taslakları). Zeynep Mac'te uyguladı ve Fake Rover ile ekrana baktı.
- Görev kimliği: GS-TURAN-GROUND-LAYOUT-001 (W10, yazılım dondurma öncesi)
- Branch: `feature/gs-turan-ground-layout`
- Amaç: Ekranı TURAN Ground referans tasarımına yaklaştırmak: 6 sekme, tek ekranlık Operasyon düzeni, yalnız sözleşmedeki veriler; eksik kutular "yok/TBD" ve nedeni.
- Ortak bileşen: Yok. Yalnız `ground_station/frontend`; MQTT contract, backend ve Fake Rover değişmedi.
- Son doğrulama: 2026-12-01 frontend 87 test + build; Fake Rover ile 6 sekme ve alan taraması ekranda denendi.
- Blokaj notu: RTK kalitesi, panorama, duraklat, manuel kontrol, modül, şerit aralığı/hız için sözleşme kararı (Oğuzhan, ADR) gerekir.
- Sonraki adım: PR incelemesi ve merge; W10 hata toplama.
