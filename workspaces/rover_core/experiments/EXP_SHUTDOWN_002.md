# EXP_SHUTDOWN_002: Launch durdurmasında dört düğümün "process has died" çıktısı

## Deney Başlığı

Canlı gösterim yığını durdurulunca (`stop_auto.sh`: her parçaya SIGINT, 8 s sonra SIGKILL) dört düğüm hata çıktısı veriyor:
- `sim_imu_adapter`, `synthetic_ground_detector` ve `rover_vehicle` `ExternalShutdownException` geri izi basıyor, sonra "process has died ... exit code 1" çıkıyor.
- `glim_ground_thinning` kapanmış bağlamda yayın yapmaya çalışınca `RCLError` veriyor.
- Örnek: EXP_NAV_031 keşif koşusunun `sim.log` dosyasında 6 geri izi ve 3 "process has died" satırı var.
- Bu bir çökme değil, ama günlüklerde gerçek hataları gizliyor.

**Kim:** insan sahibi Oğuzhan Elmas; işi yapan Oğuzhan Elmas, 2026-12-09. Dayanak: gündüz otonomi talimatı, "sırada kalan ne varsa bitir". Mod `SIMULATION_ONLY`.

## Değişiklik

**Dal:** `feature/clean-shutdown-dev` = `origin/develop` (`da67e33`) + `c4f97cf` + bu ön kayıt (cherry-pick; zorla gönderme yok).
- Dört betikte yalnız kapanış yarışı yutuluyor:
  - `ExternalShutdownException` yakalanır;
  - `glim_ground_thinning`'de `rclpy.ok()` yanlışken yayın atlanır.
- Davranış, konu, parametre ve kontrat değişmez.
- Elle doğrulama (SIGTERM, tek başına): önce 3/3 geri izi, sonra 0/3.

## Hipotez ve ölçütler (koşudan önce sabit, 2026-12-09 11:13 — ilk commit `f941da8`, `develop` dalındaki kopyası `ef80f7b`; sonra değişmez)

1. **Standart liste, EXP_LOC_006 ile aynı eşikler:**
   - çukur ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz 0; `c_below_cliff` ≥ 2/5;
   - eğim ×5 ≥ 4/5; dağ ×5 ≥ 4/5;
   - tarama ×3 ≥ 2/3; konum ×3 3/3;
   - birer kez geçer: tarama-konum, eşleme, seyir, pürüz, kaygan, duman, renkli noktalar;
   - hendek ×1: EXP_LOC_003 sapma kuralı.
2. **Gösterim yığını ×3:** `start_auto.sh` ile açılır, 90 s beklenir, `stop_auto.sh` ile durdurulur.
   - Dört düğümden `ExternalShutdownException` geri izi: 3 durdurmada toplam 0.
   - Bu dört düğüm için "process has died": 0.
   - Başka düğümlerin satırları yalnız kayda geçer.

Hepsi geçerse `develop`'a alınır.

## Ortam

- Zincir `~/ika_r18_runs/shut002/chain.sh`, `IKA-wt-shutdown`.
- Bir anda tek Gazebo: EXP_NAV_031 zinciri bitmeden başlamaz.
