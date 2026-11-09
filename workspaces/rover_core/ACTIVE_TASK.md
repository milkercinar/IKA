# Aktif Görev - Rover Core

Status: DONE (MVP R8 Nav2 + teleop komut zinciri; Current MVP R13)

- Son güncelleme: 2026-11-11
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın talebiyle ("tamam devam edelim")
- Görev kimliği: `R8-NAV2-CHAIN-034` (önceki `GATEWAY-TELEMETRY-033` `f8b9178`/`4330338`, handoff kapanışı `b704fdb`)
- Branch: `feature/autonomy-r8-nav2`
- Amaç: `CONTROL_CHAIN_ACCEPTANCE.md`'nin simülasyonda tamamı: proje Nav2 parametreleri, hedefe gidiş/engelden kaçınma, spin/backup, teleop önceliği, bayat girdi.
- Ortak bileşen: `rover_navigation` (Nav2 params, `/navigation/status`), `rover_bringup` (sim launch, RViz, test), `sandbox_dimensions.yaml` (ayak izi, Collision Monitor bölgesi), contract validator.
- Mevcut kontrol noktası: R8 DONE (simülasyon); "Nav2 Command Authority Acceptance" handoff CLOSED; R13 NEXT.
- Son doğrulama: `test_sim_navigation` iki koşu (yalnız + tam suit): yayıncılar tam; (10, 3.5) hedefi SUCCEEDED, kutuya en az 1.18 m (eşik 0.873), hata 0.37/0.38 m (eşik 0.5); spin 1.59/1.57 rad, backup 0.29/0.30 m; teleop 123/124 örnek mux'ta öncelikli, `/cmd_vel` ≤ 0.80 rad/s, bırakınca Nav2 devam; direkt `/cmd_vel` yayıncısı 0. Tam suit 124 test, 0 hata, 2 atlanan (İlker'in Git dışı model testleri). `check_velocity_authority.py --full-chain` canlı simde 4 PASS. Doğrulayıcı ayak izi ve `inf_is_valid` sapmalarını yakaladı (negatif deneme).
- Sonraki adım: R13 bounded coverage + survey state (`SurveyArea`).
- Çakışma kontrolü: `origin/develop` `b704fdb`'den beri commit öncesi yeniden kontrol edilecek.
