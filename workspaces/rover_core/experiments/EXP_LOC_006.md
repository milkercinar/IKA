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

## Sonuç (2026-12-08 14:32): **GEÇTİ**, `develop`'a alındı

`~/ika_r18_runs/loc006/reg` (aday `ec54c35`), 12:31–14:32. 29 testin 28'i geçti; düşen tek test hendek (sapma kuralı).

| Test | Sonuç | Eşik |
|---|---|---|
| çukur ×5 | 5/5; çukur 1.02 / 1.20 / 1.21 / **0.95** / 1.08 m, hendek 1.23 / 1.13 / 1.28 / 1.21 / 1.15 m; düşme 0, iz 0; `c_below_cliff` 2/5 | 5/5, ≥ 0.92 / ≥ 0.81, ≥ 2/5 |
| eğim ×5 | 5/5; tepe kilidi 0 (L2); 30° etek 5/5; yaklaşma 3.70–3.94 m | ≥ 4/5 |
| dağ ×5 | 5/5 | ≥ 4/5 |
| tarama ×3 | 3/3 | ≥ 2/3 |
| konum ×3 | 3/3 | 3/3 |
| tarama-konum, eşleme, seyir, pürüz, kaygan, duman, renkli noktalar | geçti | geçer |
| hendek | `a_lane_end` `status 6`, araç (7.76–7.89, ~0) | sapma kuralı: gerileme değil |
| L3 | `standing still: accepting` 29 testin hiçbirinde yok | sayım |

**Notlar:**
- **Aday kodu bu dizide de hiç devreye girmedi.** Davranış `develop` ile aynıydı. Faydası simülasyonda gösterilmedi.
  - Kabul gerekçesi ön kayıttaki gibi: mekanizma (EXP_LOC_004 teşhisi) + birim testleri + gerilemesizlik.
  - LOC_004/005/006 boyunca 20 eğim koşusunda tepe kilidi 0.
- **`c_below_cliff` başarısızlıkları (koşu 1, 2, 5):**
  - Koşu 1 ve 2'de dolgu kilidi izi var: `backup` anında düşüyor. Dolgulu dönüşe rağmen kilide girildi; EXP_NAV_027 inceliyor.
  - Koşu 5 farklı: 203 s denedi, `backup failed` yok.
- **Hendek dönüşünde konum hatası 0.50 m** (öteki serilerde ≤ 0.02).
  - Bu seride araç `b_back`'te 8 m geri sürdü (öteki serilerde yerinden kımıldamamıştı). Hendek dünyasında GLIM düzeltmeleri her seride reddediliyor (en büyük 7.3–11.2 m), yani dönüş yalnız odometriyle.
  - Aday hiçbir düzeltme kabul etmedi; hata adaydan değil, `develop` davranışından.
  - Ayrıca izlenecek.
- **EXP_NAV_026 sayımı:** dolgulu kapıyla eğim koşuları 10 (NAV_025 5 + bu 5), kilit izli etek düşüşü 0.
