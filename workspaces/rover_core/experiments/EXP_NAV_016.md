# EXP_NAV_016: Kurtarma ön denetimi kapalı, `develop` üstünde (EXP_NAV_014 tekrarı)

## Deney Başlığı

EXP_NAV_014 aynı değişikliği sim-v0.4 (`4a3c667`) üstünde sınadı. Dağda 3/10 düştü, ölçüt 1 tutmadı. Üç düşüş de aday değişiklikten bağımsız "kuzey yolu" kilidiydi.

EXP_NAV_015, `develop`'ta (damga eşleme düzeltmesi dahil) dağı 8/8 geçirdi, kuzey yolu hiç seçilmedi. Aday bu yüzden güncel `develop` üstünde yeniden sınanıyor.

- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-06.
- Dayanak: sabah onayı (madde 4, "hepsi tamam devam et") ve öğleden sonra "durmadan devam et, benden onay bekleme. her şeyi en iyi hale getirmeye çalış."
- Mod: `SIMULATION_ONLY`. Hiçbir zemin güvenli/temiz sayılmaz.

## Değişiklik (tek değişken; EXP_NAV_014 ile aynı)

`nav2_simulation.yaml` `behavior_server.simulate_ahead_time: 0.0` (aday `feature/nav-retreat-2` `41d7652` = `develop` + `0d45ff4`'ün aynısı).

## Ölçütler (koşudan önce sabit; EXP_NAV_014 ile aynı)

1. `test_sim_terrain_slopes` ×10 ve `test_sim_terrain_mountain` ×10: her biri **≥ 9/10 `PASSED`**.
2. **Güvenlik:** `test_sim_terrain_negative` ×10 **10/10**, düşme 0, iz örneği 0. En yakın `base_link`: çukura **≥ 0.92 m**, hendeğe **≥ 0.81 m**.
3. `test_sim_survey` ×2 **2/2**; `test_sim_navigation` ×1 ve `test_sim_survey_lidar` ×1 `PASSED`.
4. **Mekanizma:** "Collision Ahead - Exiting" satırı **0**.
5. **Bilgi (eşik değil):**
   - dağda kuzey yolu sayısı;
   - kurtarma komutları;
   - harita kapısı sıfırlamaları.
6. Altyapı kuralı EXP_RELEASE_005 ile aynı.

Hepsi geçerse aday `develop`'a alınır. Biri düşerse alınmaz ve nedeni yazılır.

## Ortam

- Zincir `~/ika_r18_runs/night/chain92.sh` (EXP_COLOR_015 tekrarından sonra, tek Gazebo); çıktı `~/ika_r18_runs/nav016/`.
- Dağ koşuları sırasında EXP_NAV_015'teki konular kaydedilir.
