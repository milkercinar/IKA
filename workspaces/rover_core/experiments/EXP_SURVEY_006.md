# EXP_SURVEY_006 — R12: tarama sırasında LiDAR kaybı

## Deney Başlığı

MVP R12 hata senaryosu "sensor loss" (LiDAR). LiDAR bulutu kesilince bütün tüketiciler aynı anda etkilenir:

- GLIM ve `lio_map_bridge` (düzeltme gelmez);
- harita projeksiyonu;
- seviye tarama ve Nav2 maliyet haritaları;
- `rover_vehicle` tazelik kilidi (R7).

Sorular:

- Tarama aracı durdurup bekliyor mu?
- Kayıp süresince geçerli kanıt yazılıyor mu?
- Kayıp yüzünden zemin yanlışlıkla "erişilemez" sayılıyor mu?
- LiDAR dönünce GLIM'in harita pozu doğru kalıyor mu (araç dururken yalnız IMU ile ~14 s sim)?

Test kancası (yalnız simülasyon): `sim.launch.py lidar_fault_gate:=true` köprüyü LiDAR için özel `/sim/sensors/lidar/points_raw` adına yönlendirir. `rover_simulation/sim_sensor_fault_gate.py` bulutu değiştirmeden (aynı damga ve frame, serileştirilmiş baytlar) sözleşme konusu `/sensors/lidar/points`'e aktarır. Çalışma zamanı parametresi `suspend` açıkken hiçbir şey aktarılmaz. Varsayılan simülasyon kapıyı başlatmaz; LiDAR'ı doğrudan köprüler.

## Hipotez

Eşikler `rover_bringup/test/test_sim_survey_lidar.py`'de koşudan önce sabitlendi (2026-11-23).

1. Kesinti düzeni: engelsiz 4 × 3 m alanda (EXP_SURVEY_001 poligonu) en az 2.0 m² geçerli tarandıktan sonra LiDAR 40 s duvar (~14 s sim) kesilir.
   - İlk 10 s'de araç ≤ 0.5 m ilerler (kilit 0.3 s sim).
   - Sonraki 30 s'de araç ≤ 0.3 m kayar ve geçerli alan ≤ 0.05 m² artar.
2. LiDAR döndükten 30 s duvar sonra ve tarama sonunda harita pozu (`map → base_link`) ile gerçek konum farkı ≤ 0.20 m ve ≤ 0.07 rad (EXP_SLAM_001 sınırları).
3. Tarama `completed` biter:
   - ulaşılabilir ≥ 11.9 m² (kayıp zemini erişilemez yapmaz);
   - geçerli / ulaşılabilir ≥ 0.98;
   - bozulmuş / ulaşılabilir ≤ 0.02;
   - kanıtsız zeminde gövde ≤ 0.5 m²;
   - şüpheli 0.
4. LiDAR bütün ikinci tarama boyunca kesik. Tarama:
   - `partial` biter, geçerli alan 0;
   - ayrıntıda "map pose not current (localization lost)" ve "survey stopped" geçer;
   - kanıtsız zeminde gövde ≤ 0.5 m²;
   - "safe / clear / cleared" geçmez.
5. Kapanış denetimi. 3 tekrar.

## Ortam

Gazebo

- Experiment ID: EXP_SURVEY_006
- Tarih/saat: 2026-11-23
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch: `feature/r12-lidar-loss`
- Container image / config: `ika-r8` (`ika-dev-sim`); `survey_simulation.yaml` değişmedi (`survey-policy-v0.1`)
- World/environment: `ika_survey_field` + `terrain_v0.2_wooded_rocky_clearing`, headless, izole partition, `lidar_fault_gate:=true`

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Sonuç

PASSED (3/3, 2026-11-23/24, `feature/r12-lidar-loss`; eşikler değişmedi).

| Koşu | Kod | İlk 10 s ilerleme | Sonraki 30 s kayma / geçerli artış | Poz hatası: kayıp öncesi / dönüşten 30 s sonra / sonda (m, rad) | Tarama 1 | Kanıtsız zeminde gövde | Tarama 2 (kesik LiDAR) | Kapı: aktarılan / düşürülen bulut |
|---|---|---|---|---|---|---|---|---|
| r12d1 | sessizlik bekçisinden önceki kod | 0.17 m | 0.00 m / 0.00 m² (2.56) | 0.036, 0.015 / 0.090, 0.015 / 0.056, 0.013 | `completed` 12/12, 404 s | 0.16 m² | `partial`, geçerli 0, bilinmeyen 4.0 m², gövde 0.00 | 1 130 / 743 |
| r12d2 | son kod | 0.17 m | 0.00 m / 0.00 m² (2.44) | 0.072, 0.032 / **0.188**, 0.033 / 0.074, 0.034 | `completed` 12/12, 369 s | 0.00 m² | `partial`, geçerli 0, bilinmeyen 4.0 m², gövde 0.00 | 1 002 / 766 |
| r12d3 | son kod | 0.17 m | 0.00 m / 0.00 m² (2.52) | 0.042, 0.017 / 0.104, 0.017 / 0.075, 0.018 | `completed` 12/12, 417 s | 0.16 m² | `partial`, geçerli 0, bilinmeyen 4.0 m², gövde 0.00 | 1 145 / 750 |

- Ulaşılabilir alan her koşuda 12.00 m². Kayıp zemini erişilemez yapmadı; bozulmuş 0, şüpheli 0.
- Kesintide zincir şöyle işledi: tazelik kilidi aracı durdurdu, GLIM düzeltme yayınlamadı, tarama "localization not current" ile yerinde bekledi (kayıp penceresinde 120 geçersiz örnek, en büyük poz yaşı 13.9 s sim). LiDAR dönünce tarama kendiliğinden sürdü.
- Tarama 2 ayrıntısı her koşuda: "map pose not current (localization lost) for 60 s, survey stopped where it stood". "safe / clear / cleared" geçmedi. En büyük poz yaşı 65.4–65.6 s.
- r12d1, dedektör sessizliği düzeltmesinden (EXP_SURVEY_007) önceki kodla koşuldu; sessizlik bekçisi bu senaryoda tetiklenmez (dedektör okumaları sürer). r12d2–3 son kodla koşuldu.
- Ek analiz (2026-11-24, kaydedilmemiş ölçüm varyantı, 3 koşu; eşikler ve test değişmedi): r12d2'deki 0.188 m'nin kaynağı arandı. LiDAR dönünce `lio_map_bridge` GLIM'in ilk düzeltmesini (1.08–1.31 m sıçrama, yalnız IMU ile kayma) reddediyor; 2 s sonra hata kayıp öncesiyle aynı (0.004/0.003, 0.059/0.058, 0.025/0.023 m). Yani kayıp hatayı büyütmüyor. TF ile gerçek konum arasındaki damga farkı ≤ 0.044 s (0.4 m/s'de ≤ 0.02 m), ölçüm hatası değil. Sapma açısı her koşuda sabit (0.0015 / 0.029 / 0.010 rad) ve konum hatası başlangıca uzaklıkla büyüyüp küçülüyor; poligonun en uzak köşesi 5.83 m'de, 0.029 × 5.83 ≈ 0.17 m (ölçülen en çok 0.179 m), 0.010 × 5.83 ≈ 0.06 m (ölçülen 0.073 m). Sonuç: hata, harita çerçevesinin açılışta dünyaya göre biraz dönük kurulmasından geliyor; LiDAR kaybından ya da dönüşten sonra oturmamadan gelmiyor. Bu yüzden "dönüşten sonra poz oturana kadar bekle" kuralı eklenmedi. Harita çerçevesi yerel ve keyfidir; tarama ve belirti konumları kendi içinde tutarlıdır. Gerçek hedefe göre ölçülen hatalar (ör. EXP_HAZARD_001 anomali hatası) bu açılış dönüklüğünü de içerir. Dönüklüğün kaynağı (aracın engebeli zeminde oturması ya da GLIM açılışı) ölçülmedi. Sonradan ölçüldü (EXP_SLAM_004, 2026-11-24): kaynak GLIM'in `LOOSE` açılış kestirimi (araç dönmüyor); `NAIVE` açılışla duruşta ≤ 0.0001 rad.
- Simülasyondur. Gerçek LiDAR arıza biçimleri (kısmi bulut, gürültü, sürücü yeniden başlatması, ağ gecikmesi) bu kancayla değil, yalnız "bulut gelmiyor" durumuyla temsil edilir. Sensör güvenilirliği, lokalizasyon başarımı, güvenlik veya temizlik iddiası değildir.

## Deneme 3 — yerli platformda pencere sim zamanına (ön kayıt 2026-12-05 ~09:55, koşudan önce sabit)

Bulgu (EXP_RELEASE_005 deneme 3, aday `c37bf8c`, yerli Humble): `test_sim_survey_lidar` 0/11.

- Test penceresi duvar saniyesiyle tanımlıydı (40 s kayıp, 10 s oturma, 30 s poz denetimi).
- Kapsayıcıda gerçek zaman çarpanı ~0.35 idi; 40 s duvar ≈ 14 s sim. Kapsayıcı kayıtlarında "14.0 s of GLIM silence" ve dönüşte 0.42 m düzeltme görülüyor.
- Yerli platformda sim neredeyse gerçek zamanlı; aynı 40 s duvar 36 s sim kesinti oldu. GLIM yalnız IMU ile kaydı; dönüşte `lio_map_bridge` 317–3134 m'lik düzeltmeleri reddetti ve son düzeltmeyi tuttu. Konum hiç "güncel" olmadı, tarama 60 s sonra `partial` bitti.
- Testin kendi açıklaması niyeti söylüyor: "loss window (wall, ~14 s sim)". Düğümün bekleme sınırı da sim zamanında (60 s).

Değişiklik (yalnız test; `feature/survey-lidar-sim-time`):

- Pencereler gerçek konum damgalarıyla sim zamanında ölçülür: kayıp 14.0 s, oturma 3.5 s, poz denetimi 10.5 s.
- Bunlar, testin tasarlandığı ve geçtiği kapsayıcı pencereleridir (40 / 10 / 30 s duvar × 0.35).
- Eşikler ve ölçütler değişmez. Sim saati durursa test düşer (300 s duvar sınırı).

Ölçüt: yerli platformda (`c37bf8c` + bu test değişikliği) 10 koşuda ≥ 9/10 geçer. EXP_RELEASE_005 ölçütüyle aynı.

Ayrı bulgu (bu denemenin konusu değil, karar Oğuzhan'da):

- ≥ ~30 s sim süren LiDAR kesintisinden sonra GLIM IMU ile kayıyor ve geri dönmüyor. Sistem güvenli tarafta kalıyor: araç bekliyor, tarama gerekçesiyle `partial` bitiyor. Ama konum kendiliğinden toparlanmıyor.
- Aday iş: uzun sessizlikten sonra GLIM'i yeniden başlatmak ya da köprünün odometri üzerinden yeniden çapalaması. Bu konum zinciri değişikliğidir; ADR ve onay gerekir.

### Deneme 3 sonucu (2026-12-05 09:37–10:18, `50dc86b` = `c37bf8c` + test değişikliği, yerli Humble) — **GEÇTİ 10/10**

- Kayıp penceresi her koşuda ölçülen 14.0 s sim; GLIM sessizliği 14.1 s (kapsayıcıdakiyle aynı).
- LiDAR dönüşünden 10.5 s sim sonra konum hatası 0.005–0.018 m, sonda 0.013–0.036 m (sınır 0.20 m).
- Her koşuda birinci tarama `completed`, ikinci (LiDAR'sız) tarama gerekçesiyle `partial`. Koşu başı 233–273 s duvar.
- Kapanış çökmesi (`parameter_bridge` −11) bu seride görülmedi; deneme 3'ün v04c koşularında vardı, ayrı izlenir.
- Kayıtlar `~/ika_r18_runs/s006c`.
- Ayrı bulgu geçerli: ≥ ~30 s sim kesintide GLIM toparlanmıyor (sistem güvenli tarafta). Karar Oğuzhan'da.
