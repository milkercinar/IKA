# Aktif Görev - Rover Core

Status: DONE (R8 ek ön engel kapısı + Gateway komut dilimi; Current MVP R13)

- Son güncelleme: 2026-11-11
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın talebiyle ("sırayla yapman gerekenleri yap, önceki gateway köprüsünü de yap, burada düzeltmen gerekenleri de düzelt")
- Görev kimliği: `GATEWAY-COMMANDS-035` (önceki `R8-NAV2-CHAIN-034` `23b9076`)
- Branch: `feature/gateway-commands-front-gate`
- Amaç: GUI simde görülen Collision Monitor kilitlenmesini kalıcı düzeltmek; 13 Kasım sunumu için Ground Station'dan Nav2 hedefi verilebilmesi.
- Ortak bileşen: `rover_vehicle` (ön kapı), Collision Monitor ayarı, `sandbox_dimensions.yaml`, `rover_gateway` (komutlar, `mission/status`), Zeynep'in UI'ı (değişmedi).
- Mevcut kontrol noktası: Teslim; Zeynep handoff "Gateway komut dilimi + ön engel kapısı" OPEN; R13 NEXT.
- Son doğrulama: Tam suit 142 test, 0 hata, 2 atlanan (İlker'in Git dışı model testleri). `test_sim_navigation` koşu 3: SUCCEEDED, hata 0.26 m, kutuya en az 1.12 m, spin 1.59 rad, backup 0.30 m, teleop önceliği ≤ 0.80 rad/s. `test_freshness_interlock` `test_2`: duvar önde Collision Monitor 0.10 m/s (yavaşlatma), aktüatör 0, geri −0.10 m/s. `rover_gateway` 26 test, 10 ardışık koşu kararlı. İzole Collision Monitor ölçümü: stop kilitler, approach tetiklenmez, slowdown oranlar. Canlı GUI sim: kutuya teleop → 0.17 m'de durdu, geri 0.26 m ve dönüş çalıştı; Ground Station API → (10, 3.5) `completed` 41 s, durdur 1 s'de `cancelled`, eve dönüş `completed`, survey `failed SURVEY_NOT_AVAILABLE`, `autonomous`, backend reddi 0.
- Sonraki adım: Sunum provası (canlı sim + UI'dan hedef); ardından R13.
- Çakışma kontrolü: `origin/develop` `23b9076`'dan beri commit öncesi yeniden kontrol edilecek.
