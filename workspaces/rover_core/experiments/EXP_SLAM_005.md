# EXP_SLAM_005 — Harita ve geçilebilirlik ızgarasında ortak damga (P13'ün yalnız damga kısmı)

## Deney Başlığı

`test_sim_mapping` test_6 ara sıra düşüşü için damga eşleme düzeltmesinin `develop`'a alınması.

- Durum: ÖN KAYIT (2026-12-06, koşudan önce sabit; sonra değişmez).
- İnsan sahibi: Oğuzhan Elmas. Onay (2026-12-06): "hepsi tamam devam et" (sabah karar listesi, madde 3).
- İşi yapan: Oğuzhan Elmas.
- Mod: `SIMULATION_ONLY`. Fiziksel hareket yok.
- Aday: `feature/mapping-stamp-pair` `35fd542` (`origin/develop` `4a3c667` üstüne tek commit).

## Neden

- `sim-v0.4` deneme 4'te `test_sim_mapping` 9/10: koşu 3, "obstacle cells must be lethal in traversability".
- EXP_NAV_011/012 tanısı: test `/mapping/map` ile `/mapping/traversability`'yi farklı yayın döngülerinden karşılaştırıyordu.
- P13'te (`7895c5e`) damga eşlemeyle `test_sim_mapping` 3/3 geçti. P13'ün harita kuralı kısımları (P3/P8/P12) bu adaya **dahil değil**.

## Değişiklik

- `map_projection.py`: bir döngünün iki ızgarası aynı damgayı taşır. Harita kuralı değişmedi.
- `test_sim_mapping.py` test_6: aynı damgalı çifti bekler; ölümcül olmayan engel hücrelerini yazdırır, sonra aynı iddiayı yapar.

## Ölçütler (koşudan önce sabit)

1. `test_sim_mapping` ×10: **10/10 `PASSED`**.
2. Gerileme, her biri ×1 `PASSED`: `test_sim_navigation`, `test_sim_terrain_negative`, `test_sim_survey_lidar`.
   - Ayrıca çukura en yakın mesafe yazılır (bilgi; ölçüt 1.0 m değişmedi).
3. Altyapı kuralı EXP_RELEASE_005 ile aynı: açılışta düşen koşu en çok 2 kez yeniden koşulur ve kayda yazılır.

Geçerse aday `develop`'a hızlı ileri alınır. Düşerse alınmaz ve neden yazılır.

- Koşu: yerli Humble, `IKA-wt-r12`, `run_sim_repeats.sh`. Zincir `~/ika_r18_runs/night/chain86.sh`, çıktı `~/ika_r18_runs/slam005/`.

## Sonuç — GEÇTİ (zincirler `chain86` 09:49–10:00 ve `chain86b` 10:01–10:13, aday `b29ddee`)

| Ölçüt | Sonuç | Durum |
|---|---|---|
| 1. `test_sim_mapping` ×10 | **10/10** `PASSED` | geçti |
| 2. `test_sim_navigation` | `PASSED` | geçti |
| 2. `test_sim_terrain_negative` | `PASSED`; çukura 1.11 m, hendeğe 0.92 m; düşme 0 | geçti |
| 2. `test_sim_survey_lidar` | `PASSED` | geçti |

- **Ek bilgi:** "occupied cells not lethal" uyarısı 10 koşunun hiçbirinde çıkmadı.
- **Birim testleri:** `rover_navigation` 49/49.
- **Sapma:** `chain86`'nın `run()` işlevi yalnız ilk test adını geçiriyordu. Negatif ve LiDAR kaybı testleri bu yüzden aynı derlemeyle `chain86b`'de koşuldu. Ölçüt ve aday değişmedi.
- **Karar:** aday `develop`'a alındı. Harita kuralı değişmedi.
- **Kayıtlar:** `~/ika_r18_runs/slam005/{mapping,regress,regress2}`.
