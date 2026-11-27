# EXP_SURVEY_008 — R12: düşük batarya (uyarıda yeni tarama reddi, kritikte kendi izinden geri dönüş)

## Deney Başlığı

MVP R12 hata senaryosu "low battery (sim)". Sahip kararı (Oğuzhan, 2026-11-24): "C, ama A daki uyarı da olsun".

- **Uyarı** (`battery.warning_pct`, %20): Gateway'in mevcut `LOW_BATTERY` bayrağıyla aynı seviye. Süren tarama devam eder; yeni tarama reddedilir (`failed`, `BATTERY_LOW`). Git ve eve dön serbest.
- **Kritik** (`battery.critical_pct`, %10): süren tarama durur. Araç yalnız kendi gittiği yoldan (kayıtlı iz, Nav2 path follower ile tersten) taramanın başladığı noktaya döner; iz yoksa yerinde bekler. Tarama `partial` biter, gerekçe ayrıntıda. Eve kendiliğinden gitmez; o operatörün `return_home` (`reason: low_battery`) kararıdır.

Test kancası: `rover_vehicle` çalışma zamanı parametresi `battery_percentage` (simülasyon; boşalma modeli yok, gerçek paket/BMS değerleri TBD).

## Hipotez

Eşikler `rover_bringup/test/test_sim_survey_battery.py`'de koşudan önce sabitlendi (2026-11-24). EXP_SURVEY_001 poligonu (4 × 3 m, engelsiz).

1. Batarya %15 (uyarı altında, kritik üstünde): yeni tarama ≤ 60 s içinde reddedilir.
   - Durum `ABORTED`; `failed` / `BATTERY_LOW`; ayrıntıda "new survey refused".
   - Geçerli alan 0; araç ≤ 0.1 m hareket eder.
2. Batarya %100'le tarama başlar, geçerli alan ≥ 4.0 m² olunca batarya %8:
   - Tarama `SUCCEEDED` ile `partial` biter; ayrıntıda "battery critical", "retraced own track towards the survey start" ve geri dönüşün sonucu "succeeded" geçer.
   - Araç sonunda taramaya başladığı noktaya ≤ 0.5 m (iki konum da gerçek konum).
   - Bütün taramada kanıtsız zeminde gövde ≤ 0.5 m².
   - Geri dönüşte giren hücre sayısı gözlem olarak raporlanır.
3. Batarya %8'de yeni tarama madde 1'deki gibi reddedilir.
4. Hiçbir ayrıntıda "safe / clear / cleared" yok. Kapanış denetimi. 3 tekrar.

### Revizyon c (2026-11-24, koşudan önce; sonuç olumsuz, geri alındı)

b1–b4'te kritik seviye 1. şeridin ortasında geldi. Araç geri dönmek için yerinde döndü ve gövde 2–4 taranmamış hücreye kısmen girdi (bkz. Sonuç). Değişiklik: araç önce kendi izi üzerinde düz geri gider (`coverage.retreat_turn_point`). Yerinde dönüşün süpürdüğü hücrelerin hepsi taranmış, kendi izi ya da poligon dışı yaklaşım zemini olan ilk noktada döner, sonra kalan izi izler. Böyle bir nokta yoksa olduğu yerde döner ve ayrıntıda bunu yazar.

Ek ölçüt (`MAX_RETREAT_UNSCANNED_CELLS = 0`): geri dönüşte gövde hiçbir taranmamış poligon hücresine girmez. Diğer ölçütler aynı; 3 tekrar (c1–c3).

Revizyon c sonucu: FAILED 3/3, değişiklik geri alındı (`develop`'a girmedi).

| Koşu | Geri gitme planı | Sonuç | Sonda başlangıca | Geri dönüşte taranmamış hücre | Durma → bitiş |
|---|---|---|---|---|---|
| c1 | 3.7 m | `back-out failed` | 1.63 m | 0 | 183 s |
| c2 | 4.1 m | `back-out failed` | 1.64 m | 0 | 197 s |
| c3 | 3.8 m | `back-out failed` | 1.64 m | 0 | 185 s |

- Taranmamış hücreye giriş 0'a indi, ama başlangıca uzaklık ölçütü (≤ 0.5 m) üçünde de kaldı.
- Neden: geri giderken `rover_vehicle` harita kapısı "reverse zeroed (unobserved ground behind)". Aracın başladığı bölgeyi öne yatık LiDAR hiç görmemiş (açılışta gövdenin altında ve arkasında). Kapı görülmemiş zemine geri gitmeyi doğru olarak engelliyor; gevşetilmedi. BackUp süresi doldu (~140 s boşa).
- Durduğu yerde (x ≈ 1.6) yerinde dönmek de 2. şeridin taranmamış hücrelerini süpürüyor. Yani bu düzende izde dönmeye uygun nokta yok; yeni yöntemin hücre kazancı ancak geri gitme başlangıca kadar sürseydi gelirdi.
- Karar: b-sürümü davranışı (olduğu yerde dönüp izi izle; 2–4 hücre, gövde ≤ 0.16 m², 60 s) korunur. Kalan sınır: kritik seviye şerit ortasında gelirse dönüşte gövde köşeleri yan şeridin taranmamış kenarına kısmen girer; bu alan ayrıntıdaki "body on unscanned ground" toplamında görünür, hücre konumu düğüm günlüğünde.

## Ortam

Gazebo

- Experiment ID: EXP_SURVEY_008
- Tarih/saat: 2026-11-24
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch: `feature/r12-low-battery` (`origin/develop` `694b17c` üstüne)
- Container image / config: `ika-r8` (`ika-dev-sim`); `survey_simulation.yaml` `battery.warning_pct` 20, `battery.critical_pct` 10 (simülasyon yer tutucusu; `survey-policy-v0.1`)
- World/environment: `ika_survey_field` + `terrain_v0.2_wooded_rocky_clearing`, headless, izole partition

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Sonuç

PASSED (b2–b4, 3/3; eşikler değişmedi).

Deneme b1 (sayılmadı, kod düzeltildi): reddedilen yeni taramada geçerli alan 0.08 m² çıktı (ölçüt 0). Sebep: tarama ızgarası kurulduktan sonra, batarya denetiminden önce gelen okumalar ızgaraya işleniyordu. Düzeltme: okumalar yalnız tarama gerçekten kabul edildikten sonra ve bitene kadar işlenir (`accepting`). Bu, biten bir taramanın ızgarasının sonradan büyümesini de engeller. Bütün taramaları etkilediği için tam regresyon koşuldu (aşağıda). b1'de kritik kısım geçmişti (geri dönüş 5.1 m, başlangıca 0.23 m).

| Koşu | Uyarı reddi | Kritikte geçerli alan / başlangıca uzaklık | Geri dönüş (iz, sonuç) | Sonda başlangıca | Geri dönüşte giren hücre | Kanıtsız zeminde gövde | Kritikte yeni tarama |
|---|---|---|---|---|---|---|---|
| b2 | `failed` `BATTERY_LOW`, 0.00 m², 0.00 m | 4.00 m², 4.09 m | 4.7 m, `succeeded` | 0.21 m | 4 | 0.16 m² | reddedildi, 0.00 m², 0.00 m |
| b3 | aynı | 4.00 m², 4.16 m | 4.8 m, `succeeded` | 0.23 m | 3 | 0.12 m² | aynı |
| b4 | aynı | 4.00 m², 4.35 m | 5.0 m, `succeeded` | 0.24 m | 2 | 0.08 m² | aynı |

- Kritik taramalar `SUCCEEDED`, `partial` / `PARTIAL_UNSCANNED_OR_UNREACHABLE`; geçerli 4.00, bilinmeyen 8.00 m². Ayrıntıda "battery critical (8% at or below 10%), survey stopped; retraced own track towards the survey start".
- Durma ile tarama sonu arası 60–62 s duvar saati. Hiçbir ayrıntıda safe/clear/cleared yok. Kapanış denetimi 3/3 OK.
- Gözlem: geri dönüşte gövde 2–4 taranmamış hücreye kısmen girdi (survey düğümünün "body entered … unscanned cell(s) … during battery retreat" kaydı). Araç izi tam üstünden değil, küçük yan sapmalarla izliyor. Bütün taramada kanıtsız zeminde gövde yine ≤ 0.16 m² (ölçüt 0.5). Geri dönüş taranmamış zemine hiç girmez demek değildir. Sıkılaştırma (iz kenarında taranmış koridor payı) sonraki iş.

Regresyon (aynı kod, `scripts/run_sim_acceptance.sh survey gateway`, 2026-11-24): `test_sim_survey`, `_faults`, `_localization`, `_lidar`, `_detector_silence`, `_battery`, `test_sim_hazard`, `test_sim_gateway_survey`, `test_sim_gateway_stop` hepsi PASSED (9/9).

Gateway (aynı dal): batarya reddinde Gateway artık genel `SURVEY_FAILED` yerine tarama düğümünün kodunu (`BATTERY_LOW`) `mission_state.error_code` ve geçici tarama durumunda iletiyor. Birim testi eklendi; `rover_gateway` 43 test 6 tam koşuda 5'i geçti. Tek düşüş, süreye bağlı eski bir testte (anomali listesinin 3.5 s içinde 3 kez gönderilmesi) yük altında oldu; değişiklikle ilgisi yok. Test sabit beklemek yerine en çok 10 s bekleyecek şekilde düzeltildi, sonra 3/3 geçti. Gateway değişikliğinden sonra Gazebo regresyonu (broker ile): `test_sim_gateway_survey`, `test_sim_gateway_stop` PASSED.

- Simülasyondur. Batarya seviyesi elle verilir; gerçek tüketim, paket kimliği ve eşikler TBD'dir. Güvenlik veya temizlik iddiası değildir.
