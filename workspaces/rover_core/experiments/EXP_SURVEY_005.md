# EXP_SURVEY_005 — R12: tarama sırasında lokalizasyon kaybı (GLIM düzeltmeleri kesilir)

## Deney Başlığı

MVP R12 hata senaryosu "localization loss". `lio_map_bridge` GLIM sustuğunda tutulan `map → odom`'u güncel damgayla yayınlamayı sürdürür. Bu yüzden tarama düğümünün "map → odom eskiyse örnek geçersiz" denetimi hiç devreye giremiyordu (kod incelemesi, 2026-11-23). Kanonik belge konum belirsizliği olan alanı `degraded_scan` sayar (MINE_AWARE_AREA_SURVEY). Revizyon: her örnek, son kabul edilen GLIM düzeltmesinin (`/localization/pose`) damgasıyla denetlenir. Eşik politikanın mevcut `map_odom_max_age_s` değeridir (2.0 s sim; politika dosyası ve sürümü değişmez).

Ön ölçüm (koşudan önce, 2026-11-23, headless sim, 120 s sürüş): örnek ile son kabul edilen düzeltme arası fark medyan 0.10 s, en fazla 0.20 s sim (376 örnek). Eşikte 10 kat pay var.

Test kancası: `lio_map_bridge` çalışma zamanı parametresi `suspend_corrections` (varsayılan false). Açıkken GLIM pozları bırakılır; GLIM izlemeyi kaybetmiş gibi `map → odom` tutulur ve `/localization/pose` gelmez.

## Hipotez

Eşikler `rover_bringup/test/test_sim_survey_localization.py`'de koşudan önce sabitlendi (2026-11-23):

1. Engelsiz 4 × 3 m alanda (EXP_SURVEY_001 poligonu) en az 2.0 m² geçerli tarandıktan sonra düzeltmeler 40 s duvar (~14 s sim) kesilir. Kesintinin ilk 10 s'sinden sonra (2.0 s sim eşik + bekleme tepkisi):
   - araç ≤ 0.3 m kayar;
   - geçerli alan ≤ 0.05 m² artar.
2. Düzeltmeler dönünce tarama sürer ve `completed` biter:
   - geçerli / ulaşılabilir ≥ 0.98;
   - bozulmuş / ulaşılabilir ≤ 0.02;
   - kanıtsız zeminde gövde ≤ 0.5 m²;
   - şüpheli 0.
3. Düzeltmeler bütün ikinci tarama boyunca kesik. Tarama:
   - `partial` biter, geçerli alan 0;
   - ayrıntıda "map pose not current (localization lost)" ve "survey stopped" geçer;
   - kanıtsız zeminde gövde ≤ 0.5 m²;
   - "safe / clear / cleared" geçmez.
4. Kapanış denetimi. 3 tekrar.

Ek regresyon (aynı kodla): EXP_SURVEY_001/003, EXP_SURVEY_004, EXP_HAZARD_001 eski eşikleriyle geçmeli. Yeni denetim normal koşuda hiçbir örneği geçersiz saymamalı. Bitiş günlüğündeki "largest localization age" ≤ 2.0 s olmalı.

## Ortam

Gazebo

- Experiment ID: EXP_SURVEY_005
- Tarih/saat: 2026-11-23
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch: `feature/r12-localization-loss`
- Container image / config: `ika-r8` (`ika-dev-sim`); `survey_simulation.yaml` değişmedi (`survey-policy-v0.1`)
- World/environment: `ika_survey_field` + `terrain_v0.2_wooded_rocky_clearing`, headless, izole partition

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Sonuç

PASSED (3/3, 2026-11-23, `feature/r12-localization-loss`; eşikler değişmedi).

| Koşu | Kesintide geçerli alan | 10 s sonra kayma / geçerli artış | Pencere taraması | Kanıtsız zeminde gövde | Tam kesinti taraması |
|---|---|---|---|---|---|
| r12l1 | 2.88 m² | 0.00 m / 0.00 m² | `completed` 12.00 / 12.00 m², 385 s | 0.16 m² | `partial`, geçerli 0, bilinmeyen 4.0 m² |
| r12l2 | 2.96 m² | 0.00 m / 0.00 m² | `completed` 12.00 / 12.00 m², 389 s | 0.12 m² | `partial`, geçerli 0, bilinmeyen 4.0 m² |
| r12l3 | 2.84 m² | 0.00 m / 0.00 m² | `completed` 12.00 / 12.00 m², 389 s | 0.24 m² | `partial`, geçerli 0, bilinmeyen 4.0 m² |

- Tarama düğümü her koşuda "no valid samples (localization not current), holding position" uyarısıyla bekledi; düzeltmeler dönünce kendiliğinden sürdü. Pencere koşusunda 115 örnek "localization not current" sayıldı ve haritaya girmedi; en büyük yaş 13.4 s sim.
- Tam kesinti: 623–624 örnek geçersiz, en büyük yaş 65.4 s. Ayrıntı: "map pose not current (localization lost) for 60 s, survey stopped where it stood". Hedef sayacında bu bitiş `detector_failed 1` olarak görünür (sayaç adı değişmedi; neden ayrıntıda yazılı).
- Ek regresyon (aynı kod, r12x): EXP_SURVEY_004 (2/2), EXP_HAZARD_001 (740 s, keep-out içinde gövde 0.00 m², anomali hatası 0.14 m), EXP_SURVEY_001/003 (6/6; box-large 2002 s) eski eşikleriyle PASSED. Bu yedi taramanın hepsinde "largest localization age" 0.10 s ve "localization not current" sayısı 0; yeni denetim normal koşuda hiçbir örneği geçersiz saymadı.

- Simülasyondur. GLIM'in gerçek izleme kaybı biçimleri (bozulma, sıçrama) bu kancayla değil, yalnız "düzeltme gelmiyor" durumuyla temsil edilir. Lokalizasyon başarımı, güvenlik veya temizlik iddiası değildir.
