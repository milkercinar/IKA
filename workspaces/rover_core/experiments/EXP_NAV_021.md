# EXP_NAV_021: Çukur payı, `min_forward_check_m` 0.5 → 0.6 (aday)

## Deney Başlığı

EXP_NAV_019 seçeneği (a). Harita kapısının en kısa ileri denetimi 0.6 m.

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-08.
- Dayanak: sahip, gece özetindeki öneriyi "tamam, onaylıyorum. devam et" diye onayladı (~05:30). Öneri: EXP_NAV_020 30° rampayı bozmazsa (a), tam regresyonla.
- Mod: `SIMULATION_ONLY`.
- Kontrat değişmez. Yalnız `config/simulation/vehicle_model.yaml`'daki bir yer tutucu değer değişiyor.
- Güvenlik zinciri gevşemez, sıkılaşır: araç çukur kenarında daha erken durur.

## Bilinenler

- `develop` çukur payı dar: `develop` eşdeğeri koşularda çukur 0.87–0.89 m, hendek 0.80 m görüldü (eşikler 0.92 / 0.81).
- **EXP_NAV_020 (teşhis, 0.6) çukur ×5:**
  - çukur 1.16 / 1.01 / 1.25 / 1.09 / 1.04 m;
  - hendek 0.90 / 0.91 / 0.93 / 1.00 / 1.02 m;
  - düşme 0, iz 0.
- `develop` 30° tabanı (37 koşu, tepe kilitleri hariç): yaklaşma çoğunlukla 3.7–4.2 m; 4.5 m üstü 2; etek hedefi düşüşü 4.

## Başlama koşulu (2026-12-08 06:04, NAV_020 eğim koşusu 1 görülmüşken yazıldı; koşu 2 aynı dakikada bitti, 2–5 sonuçlarına bakılmadı)

EXP_NAV_020 eğim ×5 en az 4/5 geçerse aday regresyonu başlar. 30° bölgesindeki düşüşler (yaklaşma > 4.5 m ya da etek hedefi `status 6`) taban oranının üstündeyse, yani 5'te 2 ya da daha fazlaysa, başlamaz ve sahibe sorulur.

## Hipotez ve ölçütler (koşulardan önce sabit, 2026-12-08 06:04; sonra değişmez)

**Dal:** `feature/nav-forward-check-06` = `origin/develop` `58719a2` (renk dalı içinde) + tek satır.

**Liste ve eşikler EXP_LOC_003/005 ile aynı:**
- `test_sim_terrain_negative` ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz örneği 0.
- `test_sim_terrain_slopes` ×5 ≥ 4/5.
- `test_sim_terrain_mountain` ×5 ≥ 4/5.
- `test_sim_survey_lidar` ×3 ≥ 2/3.
- `test_sim_localization` ×3 3/3.
- Birer kez, hepsi geçer: `test_sim_survey_localization`, `test_sim_mapping`, `test_sim_navigation`, `test_sim_terrain_rough`, `test_sim_terrain_slippery`, `test_sim_smoke`, `test_sim_colorized_points`.
- `test_sim_terrain_ditch` ×1: EXP_LOC_003 sapma kuralı. `a_lane_end` `status 6` (7.8, 0–0.45) çevresinde düşerse gerileme değildir.
- **Dar geçişler** (ileri denetim büyüyünce en çok etkilenebilecek): `test_sim_terrain_rough` ve `test_sim_survey_lidar` yukarıdaki eşiklerle zaten listede.

Hepsi geçerse `develop`'a alınır ve `DECISIONS.md` madde 4'teki 0.5 değeri güncellenir. Biri düşerse alınmaz.

## Ortam

- Zincir `~/ika_r18_runs/nav021/chain19.sh`, EXP_NAV_020 zinciri (`chain18`) bittikten sonra. `IKA-wt-surv`, bir anda tek Gazebo.

## Sonuç (2026-12-08 06:58): **GEÇMEDİ**, `develop`'a alınmadı

`~/ika_r18_runs/nav021/reg` (aday `0403a0b`), 06:29–06:57.

| Çukur koşusu | Çukur | Hendek | İz / düşme |
|---|---|---|---|
| 1 | 1.25 m | 1.11 m | 0 / 0 |
| 2 | 1.19 m | 0.92 m | 0 / 0 |
| 3 | **0.90 m** | 0.83 m | 0 / 0 |

- Koşu 3'te çukur 0.90 m, eşik 0.92 m. Aday ön kayda göre düştü.

**Sapma (sonuçtan sonra, gerekçeli):**
- Kalan liste (çukur 4–5, eğim, dağ, tarama, konum, tekliler) 06:58'de durduruldu, çünkü adayın sonucunu değiştiremezdi. Simülasyon zamanı EXP_NAV_022 teşhisine verildi.
- Durdurma süreç grubuyla yapıldı ve artık süreçler temizlendi.

**Gözlem (koşu 3 günlüğü):**
- `d_in_pit` ayağında harita kapısı ileri hareketi üç kez durdurdu: "mapped hazard ahead" sırayla (2.6, −4.6), (2.4, −4.6), (2.2, −4.6).
- Aradaki Nav2 kurtarmaları: birinciden sonra `wait` (7 s), ikinciden sonra `backup`. Geri çekildikten sonra bile bir sonraki yaklaşmada kapı aracı yaklaşık 0.2 m daha ileride durdurdu; her yaklaşmada araç biraz daha sokuldu.
- O ayakta konum hatası 0.10 m.
- **Yorum (doğrulanmadı):** pay yalnız durma mesafesiyle (0.5 ya da 0.6 m) açılmıyor. Kenara sürünme, kapının bırakmasından geliyor. Olası sebep: çukur kenarı hücrelerinin geçilebilirlik haritasında tehlike ile geçilebilir arasında gidip gelmesi. EXP_NAV_022'de kayıtla incelenecek.
