# Aktif Görev - Rover Core

Status: DONE (R8 harita kapısı: geri/dönüş hatırlanan haritaya göre; Current MVP R13)

- Son güncelleme: 2026-11-11
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın talebiyle ("arkasında döneceği zaman haritaladığı bulutta kendi konumunu ve yönelmeye çalışacağı alanı kontrol etmeli. şimdi buna göre devam et")
- Görev kimliği: `R8-MAP-GATE-036` (önceki `GATEWAY-COMMANDS-035` `86c3911`)
- Branch: `feature/r8-map-gate`
- Amaç: Kör arka alanda geri gitme ve yerinde dönüşü anlık LiDAR yerine hatırlanan 3B haritadan türeyen `/mapping/traversability`'ye göre denetlemek.
- Ortak bileşen: `rover_vehicle` (harita kapısı), Nav2 lokal maliyet haritası, `rover_gateway` (uyarı kodları), Zeynep handoff (yeni kodlar).
- Mevcut kontrol noktası: Teslim; R13 NEXT.
- Son doğrulama: Tam suit 150 test, 0 hata, 2 atlanan (İlker'in Git dışı model testleri). `rover_vehicle` 24 birim testi (harita kapısı +7). `test_freshness_interlock` `test_3`: arkada haritalı engel → aktüatör 0 (Collision Monitor −0.20 geçirir), engel kalkınca serbest. `test_sim_navigation` (revize ölçüm) iki koşu: harita hatası 0.26 m, harita-gerçek 0.01/0.00 m, backup 0.30 m. `rover_gateway` 27 test. Canlı GUI: açılışta geri kapalı (gözlenmemiş), kutuya doğru geri 0.27 m kala durdu (haritalı engel arkada), dönüş/ileri serbest; işlemci %29.3 → %33.2.
- Sonraki adım: Sunum provası; R13.
- Çakışma kontrolü: `origin/develop` `86c3911`'den beri commit öncesi yeniden kontrol edilecek.
