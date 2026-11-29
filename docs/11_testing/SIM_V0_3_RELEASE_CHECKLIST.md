# `sim-v0.3` Sürüm Kontrol Listesi (simülasyon, engebeli arazi + dağ)

Durum: TASLAK. Aday commit seçilmedi. Karar: ADR 2026-11-25 "Simülasyon Sürümleri" (Oğuzhan Elmas): `sim-v0.3` = `sim-v0.2` + dağ parkuru (EXP_TERRAIN_004). Liste geçince ekip sormadan terfi eder (`main`'e fast-forward, etiket `sim-v0.3`; [GIT_WORKFLOW.md](../04_software/GIT_WORKFLOW.md)).

Kapsam: `SIMULATION_ONLY`. Zorlu arazi dünyası (`rough_terrain_v0.4`) genel bir "dağlık, taşlık, eğimli arazi" varsayımıdır, gerçek bir alanın ölçümü değildir. Eğim ve basamak değerleri simülasyon yer tutucusudur. Taranmış zemin hiçbir yerde "güvenli / temiz / mayınsız" diye adlandırılmaz.

## 1. `sim-v0.2` listesinin bütün maddeleri

[SIM_V0_2_RELEASE_CHECKLIST.md](SIM_V0_2_RELEASE_CHECKLIST.md) madde 1–2 aday commit'te yeniden yapılır. Konum zinciri (GLIM girişi, köprü) ve planlama ayarları değiştiği için düz alan suiti yeniden koşulur; önceki sonuçlar devralınmaz.

## 2. Engebeli arazi ve dağ kabulü (`terrain` paketi)

| Parkur | Deney | Test | Eşikler | Son kayıtlı sonuç |
|---|---|---|---|---|
| P4/P5 çukur, hendek, uçurum | EXP_TERRAIN_002 | `test_sim_terrain_negative` | test dosyasında | — |
| P1 eğimler | EXP_TERRAIN_003 | `test_sim_terrain_slopes` | test dosyasında | — |
| P3 dağ (zirve ve dönüş) | EXP_TERRAIN_004 | `test_sim_terrain_mountain` | test dosyasında (zirve ve dönüş ≤ 0.6 m gerçek konumla; gövde altı gerçek eğim ≤ 22°; roll/pitch ≤ durma açısı) | — |

- [ ] Üç testin her biri aday commit'te 3 tekrarla geçti; eşikler koşudan önce sabit.
- [ ] `test_sim_mapping` ve `test_sim_survey_lidar` 3 tekrarla geçti (konum zinciri değişikliği).
- [ ] `run_sim_acceptance.sh all` (dağ dahil) bütün satırlar `PASSED`.

## 3. Açık sınırlar (sürüm notuna yazılır)

- Geçilmez eğim yer tutucusu 18° (`sim-v0.2`'de 20°). Palet simde 16°'de temiz tırmanıyor, 18–19°'de dönerken kayıyor; gerçek değer mekanik veriyle değişir.
- GLIM girişi gövde düzlemi kırpması yerine yerel araziye göre seyreltilmiş zemin; gerçek LiDAR'da doğrulanmadı.
- Merdiven (P6), eğimli tarama (P9), yan eğim (P2), taşlık geçit (P8) otonom testleri yok.
- Engel bandı (0.15 m) ile paletin simde ölçülen basamak sınırı (~8 cm) tutarsız.
- Elle Ground Station gösterimi yapılmadı.
