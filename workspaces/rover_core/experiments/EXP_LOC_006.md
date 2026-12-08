# EXP_LOC_006: Duruşta kalıcı düzeltmeyi kabul etmek (15° tepe kilidi), yeni `develop` üzerinde standart regresyon

## Deney Başlığı

EXP_LOC_004/005 adayı (`8e3f792`), çukur payı düzeltildikten sonra yeniden.
- EXP_LOC_005 yalnız `develop`'un dar çukur payı yüzünden düşmüştü (koşu 1: 0.87 / 0.80 m). Aday kodu o dizide hiç devreye girmedi.
- Pay EXP_NAV_024/025 ile `develop`'ta düzeldi (`b175a2d`).

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-08.
- Dayanak: "tamam durmadan devam et" (~11:00) ve önceki iş sırası (pay düzelince `loc-still-accept` yeniden).
- Mod: `SIMULATION_ONLY`. Kontrat değişmez.

## Değişiklik

**Dal:** `feature/loc-still-accept-2` = `origin/develop` `b175a2d` + `8e3f792` (cherry-pick; `lio_map_bridge.py` dosyası `8e3f792` ile birebir aynı).

- Araç 3 s duruyorsa ve son 20 ret edilmiş düzeltme 5 cm içinde aynıysa, düzeltme kabul edilir.
- Üst sınır 1 m; her duruşta bir kez.
- Birim testleri: `test_lio_map_bridge` + `test_terrain_hazards` 57/57.

## Hipotez ve ölçütler (koşulardan önce sabit, 2026-12-08 12:30; sonra değişmez)

**Liste ve eşikler EXP_NAV_025 ile aynı:**
- `test_sim_terrain_negative` ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz örneği 0; `c_below_cliff` en az 2/5 başarılı.
- `test_sim_terrain_slopes` ×5 ≥ 4/5.
- `test_sim_terrain_mountain` ×5 ≥ 4/5.
- `test_sim_survey_lidar` ×3 ≥ 2/3.
- `test_sim_localization` ×3 3/3.
- Birer kez, hepsi geçer: `test_sim_survey_localization`, `test_sim_mapping`, `test_sim_navigation`, `test_sim_terrain_rough`, `test_sim_terrain_slippery`, `test_sim_smoke`, `test_sim_colorized_points`.
- `test_sim_terrain_ditch` ×1: EXP_LOC_003 sapma kuralı.

**Ek (EXP_LOC_005 ile aynı):**
- **L2:** eğim ×5'te tepe kilidi 0. Tanım: `a_15deg_top` SUCCEEDED, `b_back` `status 6`, günlükte `turning sweep`.
- **L3:** her testte `standing still: accepting` satırları sayılır (eşik değil). Dağ, çukur ve taramada beklenmeyen bir kabul ayrıca incelenir.

**Sınır:** tepe kilidi `develop` eşdeğeri 29 koşuda 2 kez görüldü. 5 koşuda çıkmayabilir. O zaman kabul gerekçesi mekanizma (EXP_LOC_004 teşhisi + birim testleri) ve gerilemesizliktir; kayıt bunu açıkça yazar.

**Erken durdurma:** çukur ×5'te bir eşik düşerse kalan liste durdurulur.

Hepsi geçerse `develop`'a alınır. Biri düşerse alınmaz.

## Ortam

- Zincir `~/ika_r18_runs/loc006/chain24.sh`, `IKA-wt-edges`. Bir anda tek Gazebo.
