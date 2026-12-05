# EXP_SLAM_005 — Uzun LiDAR kesintisinden sonra GLIM'in EKF'ye yeniden çapalanması

## Deney Başlığı

Oğuzhan Elmas, 2026-12-05 sabah: "2-evet" (uzun kesintiden sonra konumun kendiliğinden toparlanması).

Bulgu (EXP_RELEASE_005 deneme 3, EXP_SURVEY_006 deneme 3):

- 36 s sim LiDAR kesintisinden sonra GLIM tutarlı izliyor ama 1.43 m kaymış (koşu 4: 1.46 m). Kesinti boyunca yalnız IMU ile ilerledi.
- Araç kesintide tazelik kilidiyle durdu, 0.17 m kıpırdadı.
- `lio_map_bridge` bu sıçramayı doğru biçimde reddetti (gidilen mesafe 1.4 m'yi açıklamıyor) ve son düzeltmeyi tuttu. Tutulan konum doğruydu (gerçeğe 0.002 m).
- Ama yeniden kilit hiç oluşmadı: konum "güncel değil" kaldı, tarama 60 s sonra `partial` bitti.

## Değişiklik (tek değişken)

`lio_map_bridge.outage_reanchor`, `relock_reanchor_max_m` 0 → 1.0 m (`lio_mapping.launch.py`, `IKA_GLIM_RELOCK_REANCHOR_M`).

Yeniden kilit sırasında GLIM'in adayları şu üç koşulu sağlarsa, GLIM'in bugünkü pozu tutulan `map -> odom` + EKF'nin koyduğu yere yeniden çapalanır:

- `accept_after` kadar art arda tutarlı;
- gidilen mesafeyle açıklanamayacak kadar uzak;
- son kabul edilen düzeltmeden bu yana araç ≤ 1.0 m gitmiş.

Bu, bozulma (degeneracy) dönüşündeki mevcut yeniden çapalamanın aynısıdır.

Değişmeyenler:

- GLIM hâlâ ıraksıyorsa (tutarlı değilse) tutulur; davranış eskisi gibi güvenli tarafta kalır.
- Araç kesintide 1 m'den çok gittiyse yeniden çapalanmaz.

Not: Oğuzhan'a "GLIM yeniden başlatılsın mı" diye soruldu. Yeniden başlatma gerekmedi, çünkü GLIM tutarlı izliyor, yalnız kaymış. Yeniden çapalama daha basit; GLIM'in haritasını da silmiyor.

## Hipotez ve kabul ölçütleri (koşudan önce sabit, 2026-12-05 ~11:10; sonra değişmez)

Aday: `feature/glim-relock-reanchor` (`origin/develop` + bu değişiklik + testte `IKA_TEST_LIDAR_LOSS_SIM_S` seçeneği). Yerli Humble.

1. Birim: `test_lio_map_bridge` 17/17, yerel CI doğrulayıcıları 6/6.
2. **Uzun kesinti** `test_sim_survey_lidar`, `IKA_TEST_LIDAR_LOSS_SIM_S=36` ×5: **≥ 4/5 `PASSED`**. Taban: aynı kesintide 0/11.
   - Testin eşikleri aynı: dönüşten sonra konum hatası ≤ 0.20 m, tarama `completed`, ikinci (LiDAR'sız) tarama `partial`.
3. Gerileme:
   - `test_sim_survey_lidar` (14 s) ×3: **3/3**;
   - `test_sim_mapping` ×3: **3/3**;
   - `test_sim_terrain_mountain` ×3: **3/3**;
   - `test_sim_terrain_slopes` ×1: `PASSED`.
4. Kaydedilecekler: "re-anchored GLIM ... after an outage" satırları, GLIM'in kayma miktarı, aracın gittiği mesafe.

Hepsi tutarsa `develop`'a girer (Oğuzhan'ın "2-evet" onayı, ADR 2026-12-05). Biri düşerse girmez ve kaydedilir.

## Ortam

- Experiment ID: EXP_SLAM_005
- Tarih: 2026-12-05
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Dal: `feature/glim-relock-reanchor`
- Fiziksel donanım: yok. Simülasyon kanıtıdır; lokalizasyon başarımı ya da güvenlik iddiası değildir.

## Sonuç

@@R@@
