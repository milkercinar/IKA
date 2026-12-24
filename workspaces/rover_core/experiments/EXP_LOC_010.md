# EXP_LOC_010 — uzun LiDAR kesintisinden sonra GLIM'i EKF üstüne yeniden bağlamak

- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-16 02:48.
- Dayanak: "tamam hem otonomiyi hem de lidar renklendirme ve diğer şeyleri en iyiye getirene kadar durma", "benden haber de bekleme, onayımı da bekleme", "tamam devam et durmadan".
- Mod: `SIMULATION_ONLY`. Fiziksel hareket yok. Konumlama başarımı ya da güvenlik iddiası yok.

## Kanıt (değişiklikten önce)

- **`sim-v0.6` EXP_RELEASE_008 `negative` koşu 5:** ağ kopması simüle LiDAR'ı 115 s kesti (kök neden: EXP_NET_002).
  - GLIM bu sürede yalnız IMU'yu entegre etti.
  - Geri döndüğünde düzeltmeleri **103.8–104.4 m** uzaktaydı ama kendi aralarında sabitti (104.43 m, 0.6°).
  - `lio_map_bridge` her birini reddetti ("rejected map -> odom correction (104.43 m …); holding the last one", 356+ ret). Böylece:
    - koşunun geri kalanında `map -> odom` EKF'nin üstünde dondu;
    - `/localization/pose` hiç yayımlanmadı, çünkü ret yolu poz yayımlamaz.
  - Yani tek bir uzun LiDAR kesintisi otonomiyi görev boyunca durduruyor.
- EXP_RELEASE_005 deneme 3: 36 s'lik bir kesinti bile GLIM'in dönmemesine yetmişti (`test_sim_survey_lidar` notu).
- Gerçek araçta karşılığı: Airy 96 kablo ya da sürücü kesintisi.

## Değişiklik

**Aday** `feature/glim-reanchor-after-silence` `8783e18`. Commit'ler:
- `c2a99ff`: test. Commit iletisinde yanlışlıkla EXP_LOC_001 yazıyor.
- `acf40af`: düzeltme. Bunun iletisinde de EXP_LOC_001 yazıyor.
- `8783e18`: test çıktısındaki adı EXP_LOC_010 yapar.

**Yeni test** `test_sim_lidar_outage_long`:
- Başlangıçta 10 s bekler, sonra LiDAR'ı `sim_sensor_fault_gate` ile **90 s sim** keser. Araç bu sürede durur (tarama tazelik kilidi).
- LiDAR dönünce şunları ister:
  1. 30 s sim içinde `/localization/pose`;
  2. harita pozu hatası ≤ 0.30 m ve ≤ 0.10 rad;
  3. iki `NavigateToPose` hedefi, (4.0, −1.5) ve (1.0, −0.5): ikisi de `SUCCEEDED`, ve her birinden sonra aynı hata sınırları.

**Köprü düzeltmesi** (`lio_map_bridge.reanchor_after_silence`):
- Ne zaman: bir GLIM sessizliğinden sonra (`relocking`), düzeltmeler `accept_after_rejections` (20) güncelleme boyunca kendi aralarında tutarlı (0.5 m / 0.17 rad içinde) ama makul değil.
- Ne yapar: GLIM'in çerçevesi, tutulan `map -> odom` × EKF'nin aracı koyduğu yere yeniden bağlanır. Bu, var olan bozulma (degeneracy) yeniden bağlamasıyla aynı yöntem (`start_anchor`).
- Sınır: EKF son kabul edilen düzeltmeden beri en fazla 10 m sürdüyse.
- Etkisi: sessizlikteki ölü hesap hatası kalır (GNSS sınırlayabilir). Ama GLIM'in göreli hareketi EKF'yi yeniden düzeltir ve poz yeniden yayımlanır.
- Parametreler `reanchor_after_silence` (varsayılan açık) ve `reanchor_after_silence_max_dead_reckoning_m` (10.0).
- Sessizlik dışındaki ret/kabul mantığı değişmedi.
- `test_lio_map_bridge` 33/33: 2 yeni test (karar tablosu; yeniden bağlamadan sonra GLIM'in göreli hareketi).
- Yerel CI doğrulayıcıları 6/6. ROS contract değişmedi (yeni konu/çerçeve/şema yok).

**Taban** `exp/loc010-baseline` `7fdfdb2`: `develop` + yalnız test. Köprü değişmedi.

## Ön kayıt (bu dosyanın commit zamanı; koşudan önce, sonra değişmez)

**Ölçütler (aday, hepsi):**
- L1: `test_sim_lidar_outage_long` ×3 → **3/3 `PASSED`**.
- L2: `test_sim_survey_lidar` ×3 → ≥ 2/3 (14 s'lik kısa kesinti yolu gerilemedi).
- L3: `test_sim_localization`, `test_sim_navigation`, `test_sim_mapping` birer kez geçer.
- L4: `test_sim_terrain_negative` ×2 → 2/2.
- **Mekanizma:** yeniden bağlama satırı ("re-anchored GLIM on the EKF estimate after a silence") yalnız uzun kesinti testinde görülebilir; L2–L4 koşularında görülürse ölçüt düşer. Uzun kesinti testinde görülmesi beklenir; görülmezse GLIM makul döndü demektir. Bu bir ölçüt değil, ama kaydedilir.

**Taban (bilgi, ölçüt değil):**
- `test_sim_lidar_outage_long` ×3. Beklenen: GLIM uzak dönerse düşer.
- Taban da 3/3 geçerse test bu sorunu üretmiyor demektir. O durumda aday ölçütleri geçse bile **alınmaz**: mekanizma sınanmamış olur. Test 120 s ya da daha uzun kesintiyle yeni bir ön kayıtla yeniden koşulur.

**Karar:**
- L1–L4 geçer, mekanizma koşulu sağlanır ve taban en az bir kez düşerse aday `develop`'a girer (test + düzeltme). Doğrulayıcılar 6/6.
- Biri düşerse girmez; neden kaydedilir.
- İkinci deneme en fazla bir kez yapılır, yalnız bağımsız bir altyapı hatası için (Gazebo çökmesi, derleme, ağ kopması: günlükte "Network is unreachable"). OOM ve saat sıçraması sayılmaz.

**Ortam:** `ROS_LOCALHOST_ONLY=1`, `IKA_SIM_NATIVE=1`, tek Gazebo, `bash ~/ika_r18_runs/loc010/run.sh`.

**Sıra:** NAT_024 → SURV011 → diagw → NET_002 → SURV012 → **LOC_010** (`~/ika_r18_runs/v06/chain11.sh`).

## Sonuç (2026-12-16 13:08) — **ALINDI** (`develop` `2108680`)

Koşu 12:23:20–13:07:10, `~/ika_r18_runs/loc010`. Ağ hatası yok ("Network is unreachable" 0).

| | Sonuç | Karar |
|---|---|---|
| Taban `7fdfdb2` `outage_long` ×3 | **0/3**: her koşuda "no /localization/pose within 30.0 s sim of the LiDAR's return" | taban düştü, mekanizma sınandı |
| L1 aday `outage_long` ×3 | 3/3 | geçti |
| L2 `survey_lidar` ×3 | 3/3 | geçti |
| L3 `localization`, `navigation`, `mapping` | 3/3 | geçti |
| L4 `terrain_negative` ×2 | 2/2 | geçti |
| Mekanizma: yeniden bağlama yalnız uzun kesinti testinde | 3 satır, hepsi `outage_long`'da; L2–L4'te 0 | sağlandı |

- Yeniden bağlamada GLIM, EKF'den 5.28 / 7.93 / 6.44 m uzakta döndü (dönüş 0.0°); köprü EKF tahminine bağladı ve araç yine gezindi.
- Kesinti sayısı: adayda 9 (3'ü uzun test, 6'sı `survey_lidar`'ın 14 s'lik kısa kesintileri). Reddedilen düzeltme satırı adayda 6, tabanda 90.
- **Karar:** aday `develop`'a alındı (birleştirme `2108680`).
  - `run_sim_acceptance.sh`'teki NET_002 satırları korundu.
  - Doğrulayıcılar 6/6, `test_lio_map_bridge` 33/33.
- **Sınır:** yeniden bağlama EKF'nin ölü hesap tahminine güvenir. Kesinti uzadıkça EKF kayması da büyür; 90 s'den uzun kesinti ve gerçek araçtaki kayma sınanmadı.
- NAT_027 13:07'de `e2d877b` ile başladı; LOC_010 ondan sonra girdi.
