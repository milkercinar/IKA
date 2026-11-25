# `sim-v0.2` Sürüm Kontrol Listesi (simülasyon, engebeli arazi)

Durum: **GEÇTİ, terfi edildi (2026-11-25)**: kayıt [EXP_RELEASE_003](../../workspaces/rover_core/experiments/EXP_RELEASE_003.md); aday bu listeyi işaretleyen `develop` commit'i, etiket `sim-v0.2`. Karar: ADR 2026-11-25 "Simülasyon Sürümleri" (Oğuzhan Elmas): `sim-v0.1` = `c78ba95` düz alan; **`sim-v0.2` = çukur/hendek/uçurum + eğimler**; `sim-v0.3` = `sim-v0.2` + dağ. Liste geçince ekip sormadan terfi eder. Terfi (`main`'e fast-forward ve etiket `sim-v0.2`) Oğuzhan'ın kararıdır; 2026-11-25'ten beri liste geçince ekip da onun adına yapabilir ([GIT_WORKFLOW.md](../04_software/GIT_WORKFLOW.md)).

Kapsam: `SIMULATION_ONLY`. Zorlu arazi dünyası genel bir "dağlık, taşlık, eğimli arazi" varsayımıdır, gerçek bir alanın ölçümü değildir ([ROUGH_TERRAIN_TEST_WORLD.md](../08_simulation_gazebo/ROUGH_TERRAIN_TEST_WORLD.md)). Eğim, basamak ve devrilme değerleri simülasyon yer tutucusudur ([ROUGH_TERRAIN_AUTONOMY.md](../05_autonomy/ROUGH_TERRAIN_AUTONOMY.md)). Taranmış zemin hiçbir yerde "güvenli / temiz / mayınsız" diye adlandırılmaz.

## 1. `sim-v0.1` listesinin bütün maddeleri

[SIM_V0_1_RELEASE_CHECKLIST.md](SIM_V0_1_RELEASE_CHECKLIST.md) madde 1–6 aday commit'te yeniden yapılır. R16 değişiklikleri konum ve harita zincirini değiştirdiği için düz alan suiti yeniden koşulur; `sim-v0.1` sonucu devralınmaz.

## 2. Engebeli arazi kabulü (`terrain` paketi)

Komut: `IKA_CANDIDATE_COMMIT=<aday sha> bash scripts/run_sim_acceptance.sh all` (`terrain` dahil) ya da ayrıca `... terrain`.

| Parkur | Deney | Test | Eşikler | Son kayıtlı sonuç |
|---|---|---|---|---|
| P4/P5 çukur, hendek, uçurum | EXP_TERRAIN_002 | `test_sim_terrain_negative` | test dosyasında (gövde tehlike poligonuna 0 giriş, düşme 0) | 3/3 PASSED (2026-11-25, `53c49c8`) |
| P1 eğimler 15°/25°/30° | EXP_TERRAIN_003 | `test_sim_terrain_slopes` | test dosyasında (15° çık-in ≤ 0.6 m; 25° şeride ≤ 0.35 m; 30° platforma çıkmaz) | 3/3 PASSED (2026-11-25, `53c49c8`) |

- [x] İki testin her biri aday commit'te 3 tekrarla geçti; eşikler koşudan önce sabit. (Dağ, EXP_TERRAIN_004, `sim-v0.3`'tedir.)
- [x] Düz alan suiti (`smoke`, `survey`, `gateway`) aynı adayda geçti: 19/21 + iki kapanış hatası (upstream `ros_gz_bridge`), test kapanış yardımcısıyla yeniden 3/3 (EXP_RELEASE_003).

## 3. Açık sınırlar (sürüm notuna yazılır)

- Dağ parkuru (EXP_TERRAIN_004) geçmiyor: araç ~1.5 m'ye tırmanıyor, 18–19°'lik yamaçta dönemiyor; `sim-v0.3` kapsamı.
- Merdiven modu (P6) ve basamak aşma mekanik tasarıma bağlı; `sim-v0.2` kapsamında değil.
- Eğimli tarama (P9), yan eğim (P2) ve taşlık geçit (P8) otonom testleri yok.
- 30° denemesinde ileri harita kapısı aracı dipte durdurduğu için eğim bekçisi simde senaryo testiyle gösterilmedi; birim testleri var.
- Uçurumun altına erişim rampasıyla inme (EXP_TERRAIN_002 c) tamamlanmıyor; test bunu zorunlu tutmuyor.
- Gerçek palet kayması, IMU kalitesi ve araç sınırları ölçülmedi (H hattı).
