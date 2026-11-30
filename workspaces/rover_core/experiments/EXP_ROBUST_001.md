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

(koşular sürüyor)

## Yorum

## Karar
