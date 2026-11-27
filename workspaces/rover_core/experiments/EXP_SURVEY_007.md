# EXP_SURVEY_007 — R12: tarama sırasında dedektör sessizliği (okuma gelmez)

## Deney Başlığı

MVP R12 hata senaryosu "sensor/detector loss". Kod incelemesinde (2026-11-23) bir boşluk bulundu. Dedektör sürücüsü ya da kablosu arızalanınca okuma hiç gelmez, dolayısıyla geçersiz örnek de gelmez. Tarama düğümünün dedektör bekçisi (EXP_SURVEY_004) yalnız art arda geçersiz örneğe bakıyordu. Sessizlikte bekçi tetiklenmiyor, araç kanıtsız zeminde sürmeye devam ediyordu.

Revizyon: `detector_watch.silence_s` (1.0 s sim, 10 Hz'de 10 okuma) boyunca okuma gelmezse dedektör "başarısız" sayılır. Araç aynı biçimde yerinde bekler. Sessizlikten önceki geçerli okumalar toparlanma sayılmaz. Gerekçe "no detector readings (detector silent)". Politikaya yalnız bu anahtar eklendi (`survey-policy-v0.1`, simülasyon yer tutucusu).

Test kancası: sentetik dedektörün çalışma zamanı parametresi `force_silent` (varsayılan false). Açıkken okuma yayınlanmaz; durum `ERROR` olur.

## Hipotez

Eşikler `rover_bringup/test/test_sim_survey_detector_silence.py`'de koşudan önce sabitlendi (2026-11-23):

1. Engelsiz 4 × 3 m alanda (EXP_SURVEY_001 poligonu) en az 2.0 m² geçerli tarandıktan sonra dedektör 40 s duvar (~14 s sim) susturulur. İlk 10 s'den sonra:
   - araç ≤ 0.3 m kayar;
   - geçerli alan ≤ 0.05 m² artar.
2. Okumalar dönünce tarama sürer ve `completed` biter:
   - geçerli / ulaşılabilir ≥ 0.98;
   - bozulmuş / ulaşılabilir ≤ 0.02;
   - kanıtsız zeminde gövde ≤ 0.5 m²;
   - şüpheli 0.
3. Dedektör bütün ikinci tarama boyunca sessiz. Tarama:
   - `partial` biter, geçerli alan 0;
   - ayrıntıda "no detector readings (detector silent)" ve "survey stopped" geçer;
   - kanıtsız zeminde gövde ≤ 0.5 m²;
   - "safe / clear / cleared" geçmez.
4. Kapanış denetimi. 3 tekrar.

Ek regresyon (aynı kodla): EXP_SURVEY_004, EXP_SURVEY_005, EXP_HAZARD_001 ve EXP_SURVEY_001/003 eski eşikleriyle geçmeli. Normal koşuda sessizlik bekçisi tetiklenmemeli ("detector silent" günlükte geçmez).

## Ortam

Gazebo

- Experiment ID: EXP_SURVEY_007
- Tarih/saat: 2026-11-23
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch: `feature/r12-lidar-loss`
- Container image / config: `ika-r8` (`ika-dev-sim`); `survey_simulation.yaml` `detector_watch.silence_s` eklendi (`survey-policy-v0.1`)
- World/environment: `ika_survey_field` + `terrain_v0.2_wooded_rocky_clearing`, headless, izole partition

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Sonuç

PASSED (3/3, 2026-11-23, `feature/r12-lidar-loss`; eşikler değişmedi).

| Koşu | Sessizlikten 10 s sonra: kayma / geçerli artış | Tarama 1 | Kanıtsız zeminde gövde | Tarama 2 (sessiz dedektör) |
|---|---|---|---|---|
| r12q1 | 0.00 m / 0.00 m² (2.16) | `completed` 12/12, 401 s | 0.28 m² | `partial`, geçerli 0, bilinmeyen 4.0 m², gövde 0.00 |
| r12q2 | 0.00 m / 0.00 m² (2.48) | `completed` 12/12, 395 s | 0.32 m² | `partial`, geçerli 0, bilinmeyen 4.0 m², gövde 0.00 |
| r12q3 | 0.00 m / 0.00 m² (2.48) | `completed` 12/12, 392 s | 0.36 m² | `partial`, geçerli 0, bilinmeyen 4.0 m², gövde 0.00 |

- Günlük: "no valid samples (no detector readings), holding position". Tarama 2 ayrıntısı her koşuda "no detector readings (detector silent) for 60 s, survey stopped where it stood". "safe / clear / cleared" geçmedi; bozulmuş 0, şüpheli 0.
- Gözlem: sessizlik 1.0 s sim sonra fark edildiği için araç bu sürede ~4 tarama hücresi kadar kanıtsız zemine girdi ("body entered 4 unscanned cell(s) … during holding for the detector"). Bu yüzden tarama 1'de kanıtsız zeminde gövde 0.28–0.36 m², normal koşulardaki 0.16–0.24 m²'den büyük; eşik (0.5 m²) içinde. Bu süre gerçek dedektörün hızına bağlıdır (TBD).
- Ek regresyon (son kod, r12y): EXP_SURVEY_004 PASSED (pencere 0.37 m, bozulmuş 0.40 m²; tamamen bozulmuşta `partial` "detector samples not valid for 60 s"), EXP_HAZARD_001 PASSED (634 s, anomali hatası 0.12 m, keep-out içinde gövde 0 örnek), EXP_SURVEY_001/003 6/6 PASSED (box-large 2248 s, pillar 1230 s, box-small 951 s), EXP_SURVEY_005 PASSED (10 s sonra kayma 0.00 m, artış 0.00 m²; `completed` 12/12; tamamen kayıpta `partial`). Bu dört günlükte "detector silent" 0 kez geçti; en büyük poz yaşı 0.10–0.30 s.
- Simülasyondur. Fiziksel dedektörün hızı, arıza biçimleri ve sessizlik eşiği TBD'dir; 1.0 s yalnız simülasyon yer tutucusudur. Dedektör başarımı, güvenlik veya temizlik iddiası değildir.
