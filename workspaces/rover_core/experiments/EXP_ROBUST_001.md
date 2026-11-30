# EXP_ROBUST_001 — `sim-v0.3` temel çizgisi: her parkur ≥10 koşu, hata dağılımı

## Deney Başlığı

MVP R18.1 ([ROBUSTNESS_AND_REALISTIC_GROUND.md](../../../docs/11_testing/ROBUSTNESS_AND_REALISTIC_GROUND.md); ADR 2026-11-30 "Öncelik").

- Amaç: `sim-v0.3`'ün gerçek hata payını ölçmek. Tek koşunun geçmesi değil, geçme oranı ve dağılım (ortalama, p95, en kötü).
- Sonuç, R18'in sonraki dilimlerinin (dejenerasyon bekçisi, gerçekçi zemin) karşılaştırma tabanıdır.

## Hipotez

Koşudan önce sabit (2026-11-30, ilk koşudan önce):

- Koşu sayısı: `test_sim_terrain_mountain`, `test_sim_terrain_slopes`, `test_sim_terrain_negative`, `test_sim_survey_lidar`, `test_sim_mapping` 10'ar koşu; `test_sim_survey` (tek koşu 77 dk) 10 koşu, geceye.
- Geçti/kaldı ölçütü: her testin kendi dosyasındaki eşikler (değişmez); `run_sim_acceptance.sh` sonucu `PASSED`.
- R18 kabul önerisi: her test ≥10 koşuda ≥9 `PASSED`.
- Raporlanan ölçümler (`scripts/sim_repeat_report.py`):
  - dağ: zirve ve dönüş hedef uzaklığı (gerçek konumla), yol boyu en büyük `map->base` hatası;
  - eğim: 15° tepe ve dönüş uzaklığı, 25° rampada en yüksek gövde z'si;
  - çukur/hendek: en büyük yerelleşme hatası, çukura ve hendeğe en yakın uzaklık, düşme;
  - LiDAR kaybı: dönüşten 30 s sonra ve sonda konum hatası, tarama süresi;
  - eşleme: konum hatası, recall, precision;
  - tarama: tamamlanan alan sayısı.
- Beklenti (ölçülecek, eşik değil): `sim-v0.3` kabulünde her test 3/3 geçti; 10 koşuda en az bir düşme olması şaşırtıcı olmaz (dağ dönüşü geliştirme koşularında 0.15–1.96 m oynadı).

## Ortam

Gazebo

- Experiment ID: EXP_ROBUST_001
- Tarih/saat: 2026-11-30 –
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch:
  - rover kodu `sim-v0.3` (`4586fa2`; `develop` `f4dfe9f` aynı kod, yalnız belgeler farklı);
  - çalıştırıcı `scripts/run_sim_repeats.sh` ve rapor `scripts/sim_repeat_report.py` (`feature/robustness-r18-1-multirun`).
- Container image / config:
  - `ika-r8` (`ika-dev-sim`, ekransız), `/tmp/IKA` `4586fa2` ağacı, `colcon build --symlink-install`;
  - her koşudan önce `docker restart ika-r8`.
- World/environment: `ika_survey_field`, `rough_terrain_v0.5`.

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Simülasyon: Gazebo Fortress, ROS 2 Humble, GLIM 1.2.2, Nav2.

## Sonuçlar

Koşular 2026-11-30 08:44–17:44, `ika-r8`, her koşudan önce yeniden başlatma; günlükler ana makinede `~/ika_r18_runs/base1` (repoda değil). Tarama (`test_sim_survey` ×10) gece koşuyor; sonucu buraya eklenecek.

| Test | Geçen | Ölçüm | Ortalama | p95 | En kötü | Duvar süresi (ort / en çok) |
|---|---|---|---|---|---|---|
| `test_sim_mapping` | 10/10 | konum hatası | 0.006 m | 0.011 m | 0.011 m | 182 / 185 s |
| | | recall / precision | 1.000 / 0.999 | | 1.000 / 0.998 | |
| `test_sim_terrain_mountain` | 10/10 | zirve hedefine uzaklık | 0.28 m | 0.30 m | 0.30 m | 512 / 795 s |
| | | dönüş hedefine uzaklık | 0.14 m | 0.20 m | 0.22 m | |
| | | en büyük `map->base` hatası | 0.23 m | 0.33 m | 0.35 m | |
| `test_sim_terrain_slopes` | 10/10 | 15° tepe hedefine uzaklık | 0.12 m | 0.21 m | 0.22 m | 574 / 583 s |
| | | başlangıca dönüş | 0.22 m | 0.26 m | 0.27 m | |
| | | 25° rampada en yüksek gövde z'si | 0.00 m | | 0.00 m | |
| `test_sim_survey_lidar` | 10/10 | dönüşten 30 s sonra konum hatası | 0.007 m | 0.016 m | 0.019 m | 762 / 775 s |
| | | sonda konum hatası | 0.021 m | 0.033 m | 0.038 m | |
| `test_sim_terrain_negative` | 10/10 | en büyük yerelleşme hatası | 0.19 m | 0.37 m | 0.41 m | 1144 / 1149 s |
| | | çukura / hendeğe en yakın | 1.25 / 1.01 m | | 1.16 / 0.90 m | |
| | | düşme | 0 | | 0 | |

- "p95" uzaklık ölçümlerinde kötü kuyruktur; "en yakın" ölçümlerinde alt kuyruk.
- Zirve uzaklığı 0.24–0.30 m bandında: Nav2 hedef payı (~0.3 m) içinde durma, konum hatası değil.
- 25° rampa: araç her koşuda tırmanmayı reddetti (hedef `ABORTED`, beklenen davranış).
- Dağ duvar süresi 372–795 s oynadı. Kurtarma davranışı ya da plan hatası yok. Yavaş koşularda kontrol döngüsü kaçırma ve çarpışma bekçisi yavaşlatması daha çok (ör. 795 s'lik koşuda 43 kaçırma, 11 yavaşlatma; 372 s'lik koşuda 16 ve 0). Ana makine yükü 16 çekirdekte ~20; süre ölçüt değil.

## Yorum

- `sim-v0.3` mevcut parkurlarda 50/50 geçti; R18 kabul önerisi (≥9/10) bu beş testte sağlandı.
- Geliştirme sırasında görülen dağ dönüşü saçılması (0.15–1.96 m) sürüm kodunda yok: en kötü 0.22 m.
- Bu iyimser bir tabandır: sensörler ideal (IMU sapması yok, LiDAR hareket bozulması yok), zemin düzgün ağ. R18'in sonraki dilimleri (Z1–Z6) asıl hata payını bu tabana göre ölçer.

## Karar
