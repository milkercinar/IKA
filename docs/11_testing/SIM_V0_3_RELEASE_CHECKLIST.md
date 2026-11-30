# `sim-v0.3` Sürüm Kontrol Listesi (simülasyon, engebeli arazi + dağ)

Durum: **GEÇTİ, terfi edildi (2026-11-30)**. Kayıt: [EXP_RELEASE_004](../../workspaces/rover_core/experiments/EXP_RELEASE_004.md).

- Rover kodu: aday `4586fa2`. Bu listeyi işaretleyen `develop` commit'i `main`'e gider; etiket `sim-v0.3`.
- Karar: ADR 2026-11-25 "Simülasyon Sürümleri" (Oğuzhan Elmas): `sim-v0.3` = `sim-v0.2` + dağ parkuru (EXP_TERRAIN_004).
- Liste geçince ekip sormadan terfi eder: `main`'e fast-forward ve etiket ([GIT_WORKFLOW.md](../04_software/GIT_WORKFLOW.md)).
- Teknik kararlar: ADR 2026-11-29 "R16 Dağ".

Kapsam: `SIMULATION_ONLY`.

- Zorlu arazi dünyası (`rough_terrain_v0.5`) genel bir "dağlık, taşlık, eğimli arazi" varsayımıdır, gerçek bir alanın ölçümü değildir.
- Eğim ve basamak değerleri simülasyon yer tutucusudur.
- Taranmış zemin hiçbir yerde "güvenli / temiz / mayınsız" diye adlandırılmaz.

## 1. `sim-v0.2` listesinin bütün maddeleri

[SIM_V0_2_RELEASE_CHECKLIST.md](SIM_V0_2_RELEASE_CHECKLIST.md) madde 1–2 aday commit'te yeniden yapılır. Konum zinciri (GLIM girişi, köprü) ve planlama ayarları değiştiği için düz alan suiti yeniden koşulur; önceki sonuçlar devralınmaz.

- [x] Düz alan suiti (`smoke`, `survey`, `gateway`) aday commit'te geçti. Tek istisna: `test_sim_survey_lidar` tam pakette açılışta düştü; neden altyapı, ölçüt değil. Ayrı 3/3 PASSED.
- [x] Yerel CI doğrulayıcıları ve beş çalışma profili geçti; compose yapılandırmaları çözüldü.
- [x] Birim testleri (`colcon test`, `rover_bringup` ve değişmeyen `rover_interfaces` hariç): 308 test, 0 hata.
- [x] `test_sim_gateway_reconnect` ve `test_sim_ground_station_backend` yeniden koşulmadı. `rover_gateway`, `ground_station` ve `compatibility` `sim-v0.2`'den beri değişmedi (`git diff origin/main` boş).

## 2. Engebeli arazi ve dağ kabulü (`terrain` paketi)

| Parkur | Deney | Test | Eşikler | Sonuç (aday `4586fa2`) |
|---|---|---|---|---|
| P4/P5 çukur, hendek, uçurum | EXP_TERRAIN_002 | `test_sim_terrain_negative` | test dosyasında | 3/3 PASSED |
| P1 eğimler | EXP_TERRAIN_003 | `test_sim_terrain_slopes` | test dosyasında | 3/3 PASSED |
| P3 dağ (zirve ve dönüş) | EXP_TERRAIN_004 | `test_sim_terrain_mountain` | test dosyasında: zirve ve dönüş ≤ 0.6 m gerçek konumla; gövde altı gerçek eğim ≤ 22°; roll/pitch ≤ durma açısı | 3/3 PASSED; tam pakette zirve 0.31 m, dönüş 0.15 m |

- [x] Üç testin her biri aday commit'te 3 tekrarla geçti; eşikler koşudan önce sabit.
- [x] `test_sim_mapping` (recall 1.000, 19/19) ve `test_sim_survey_lidar` 3 tekrarla geçti. Konum zinciri değiştiği için yeniden koşuldular.
- [x] `run_sim_acceptance.sh all` (dağ dahil): 22 satırdan 21'i `PASSED`. `test_sim_survey_lidar` açılış altyapı hatasıyla düştü; sonra 3/3 PASSED.

## 3. Açık sınırlar (sürüm notuna yazılır)

- Geçilmez eğim yer tutucusu 18° (`sim-v0.2`'de 20°). Palet simde 16°'de temiz tırmanıyor, 18–19°'de dönerken kayıyor; gerçek değer mekanik veriyle değişir.
- GLIM girişi gövde düzlemi kırpması yerine yerel araziye göre seyreltilmiş zemin; poz kaynağı karma. Gerçek LiDAR'da doğrulanmadı.
- `map` artık başlangıç pozu ve yönünde. Önceden GLIM'in rastgele ilk yönüyle ~1.7° dönüktü.
- Özniteliksiz düz sahnede GLIM kaçışı:
  - simde dünyaya eklenen nesne şeridi bu boşluğu kapatır, riski kaldırmaz;
  - dejenerasyon bekçisi yok.
- LiDAR kesintisi ve kabul ölçümleri `ika-r8`'de sayılır. Ekranlı `ika-gui-test` GLIM'in yalnız IMU ile kaymasını büyütüyor.
- Merdiven (P6), eğimli tarama (P9), yan eğim (P2), taşlık geçit (P8) otonom testleri yok.
- Engel bandı (0.15 m) ile paletin simde ölçülen basamak sınırı (~8 cm) tutarsız.
- Elle Ground Station gösterimi yapılmadı.
- Sağlamlık 3 koşuyla gösterildi; hata dağılımı ve gerçekçi zemin (çakıl, ot, pürüz, kaygan) R18'de ([ROBUSTNESS_AND_REALISTIC_GROUND.md](ROBUSTNESS_AND_REALISTIC_GROUND.md)).
