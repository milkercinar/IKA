# EXP_LOC_005: Duruşta kalıcı düzeltmeyi kabul etmek; standart regresyon

## Deney Başlığı

EXP_LOC_004 ile aynı kod (`feature/loc-still-accept`, `8e3f792`), standart aday regresyonuyla.

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-08 gecesi.
- Dayanak: "tamam sabaha kadar düzeltmelere devam et, durma benden haber bekleme".
- Mod: `SIMULATION_ONLY`. Kontrat değişmez.

## Neden yeni deney

EXP_LOC_004'ün L1 eşiği (eğim ×10 ≥ 9/10) ön kayıt hatasıydı:

- `develop`'un 30° bölgesindeki kendi düşüş oranını hesaba katmadı (yaklaşma > 4.5 m ya da etek hedefi `status 6`).
- Son `develop` eşdeğeri serilerde bu düşüş 29 koşunun 4'ünde görüldü: `color017/reg_alone` 2, `loc002/reg` 1, `loc004/slopes` 2 ve 4.
- Bu oranla 10 koşuda en az 9 geçiş olasılığı yaklaşık %58'dir.

LOC_004 koşu 2 ve 4 bu türden düştü:
- aday kodu o koşularda hiç devreye girmedi (0 duruşta kabul, 0 ret);
- yayımlanan konum gerçek konumdan yaklaşık 0.1 m farklıydı.

LOC_004'ün sonucu değiştirilmez: "geçmedi" olarak kalır.

Bu deney, LOC_004'ün eşiğini gevşetmez. Bütün `develop` adaylarına uygulanan standart listeyi kullanır; eşikler LOC_004 verisine göre seçilmedi, EXP_LOC_001–003 ile birebir aynıdır. Ek olarak tepe kilidi ölçütü vardır.

## Hipotez ve ölçütler (koşulardan önce sabit, 2026-12-08 02:20; sonra değişmez)

**Dal:** `feature/loc-still-accept` (`8e3f792`, `develop` `f5b99d3` + aday). `develop` sonra yalnız kayıt dosyalarıyla ilerledi.

**Liste ve eşikler EXP_LOC_003 ile aynı:**
- `test_sim_terrain_negative` ×5: 5/5; çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz örneği 0.
- `test_sim_terrain_slopes` ×5 ≥ 4/5.
- `test_sim_terrain_mountain` ×5 ≥ 4/5.
- `test_sim_survey_lidar` ×3 ≥ 2/3.
- `test_sim_localization` ×3 3/3.
- Birer kez, hepsi geçer: `test_sim_survey_localization`, `test_sim_mapping`, `test_sim_navigation`, `test_sim_terrain_rough`, `test_sim_terrain_slippery`, `test_sim_smoke`, `test_sim_colorized_points`.
- `test_sim_terrain_ditch` ×1: EXP_LOC_003 sapma kuralı. `a_lane_end` `status 6` (7.8, 0–0.45) çevresinde düşerse gerileme değildir.

**Ek ölçütler:**
- **L2:** eğim ×5'te tepe kilidi 0. Tanım EXP_LOC_004 ile aynı: `a_15deg_top` SUCCEEDED, `b_back` `status 6`, log'da `turning sweep`.
- **L3:** her testte `standing still: accepting` satırları sayılır ve raporlanır (eşik değil). Dağ, çukur ve tarama testlerinde beklenmeyen bir kabul varsa ayrıca incelenir.

Hepsi geçerse `develop`'a alınır. Biri düşerse alınmaz.

**Sınır:** tepe kilidi aynı 29 koşuda 2 kez görüldü (`loc002/reg` 5, `loc003/reg` 2). 5 koşuluk eğim serisinde kilit çıkmayabilir. O zaman adayın faydası simülasyonda gösterilmemiş olur; kabul gerekçesi mekanizma (EXP_LOC_004 teşhisi + birim testleri) ve gerilemesizliktir. Kayıt bunu açıkça yazar.

## Ortam

- Zincir `~/ika_r18_runs/loc005/chain17.sh`, EXP_LOC_004 zinciri (`chain16`) bittikten sonra. `IKA-wt-edges`, bir anda tek Gazebo.
