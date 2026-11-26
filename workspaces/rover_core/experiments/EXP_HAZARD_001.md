# EXP_HAZARD_001 — R14 dilim 1: şüpheli tehlike bölgesi, keep-out ve yeniden planlama

## Deney Başlığı

MVP R14 dilim 1 (ADR 2026-11-22 "R14 Dilim 1"): tarama sırasında dedektör belirtileri kümelenip `/perception/ground_anomalies`'e (Rover Core geçici üreticisi, B4 gelene kadar), oradan `rover_hazard` ile `/mapping/hazard_zones` ve Nav2 KeepoutFilter maskesine dönüşür. Tarama hedefi iptal edilir, araç taranmış izde geri çekilir, bölgenin etrafından yeniden planlanır ve operatör onayı olmadan devam edilir (AREA_SURVEY_AND_HAZARD_ROUTING madde 5).

## Hipotez

Eşikler `rover_bringup/test/test_sim_hazard.py`'de koşudan önce sabitlendi:

1. Sanal inert hedef `inert_01` (3.0, 1.5) çevresindeki 3.5 × 2.8 m poligonda (1.0..4.5, 0.0..2.8) tarama: yalnız **1** anomali; hedefe uzaklığı ≤ **0.35 m**; `observation_count` ≥ 4; `confidence` < 1; `evidence_source` geçici üretici etiketi.
2. Tek bölge, sınıfı `SUSPECTED_HAZARD`, çokgeni hedefi içerir. Nav2 global maliyet haritası yayınında hedef hücresi ölümcül (`OccupancyGrid` 100 = maliyet 254; KeepoutFilter zinciri çalışır; yerel haritada bilerek yok).
3. En az bir `hazard replans`. İlk bölgeden **60 s duvar** sonra (~20 s sim, headless RTF ~0.35) yer gerçeği ayak izi hedefi **hiç** örtmez (düğümden bağımsız ölçüm). Düğümün kendi ölçümü "body in keep-out after reaction" = **0.00 m²** (bölge hücresi `keepout.reaction_s` 20 s sim'den eskiyse sayılır). Gövde geçerli kanıtsız zeminde ≤ 0.5 m².
4. Tarama **`completed`**; keep-out alanı > 0 ve `unreachable_area_m2` içinde; şüpheli ≥ 1; geçerli / ulaşılabilir ≥ 0.98; ayrıntıda "safe / clear / cleared / mine-free" yok.
5. Kapanış kontrolü (test_sim_survey ile aynı dar istisnalar). 3 tekrar; ayrıca EXP_SURVEY_003/004 regresyonu R14 koduyla (anomali üreticisi ve `rover_hazard` artık her navigasyonlu simde çalışır).

## Ortam

Gazebo

- Experiment ID: EXP_HAZARD_001
- Tarih/saat: 2026-11-22
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch / dirty state: `feature/hazard-r14-keepout`
- Container image / config: `ika-dev-sim:latest` `4690f94ab62b`; `survey_simulation.yaml` (`anomaly_baseline` 0.45 m / 4 / 0.20 m, `keepout.reaction_s` 20, `keepout.extra_hole_rounds` 2), `hazard_simulation.yaml` (`hazard-policy-v0.1`: pay 0.30 m, 16 köşe, maske 0.20 m)
- World/environment: `ika_survey_field` + `terrain_v0.2_wooded_rocky_clearing`, headless, izole partition

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Sonuç

### Deneme 1 — geçersiz (açılış hatası)

- `hazard_zone_manager` açılışta öldü (`KeyError: 'zone'`): `sim.launch.py` `survey.launch.py` ile `hazard.launch.py`'yi aynı kapsamda içeriyor ve ikisi de `policy_file` argümanı tanımlıyordu; tehlike düğümü tarama politikasını okudu. Birim testleri bunu göremezdi.
- Düzeltme: argüman `hazard_policy_file`; `rover_hazard/test/test_launch_arguments.py` iki launch dosyasının ortak argüman adı olmadığını denetler (eski dosyada çakışmayı yakaladığı doğrulandı). Koşu durduruldu.

### Deneme 2 — FAILED (yalnız madde 3, gövde)

`develop` `f36019e` + R14; 568 s duvar.

- Geçenler: tek anomali (3.18, 1.26), hata **0.30 m**, belirsizlik 0.20 m, güven 0.28, n 6, kaynak etiketi doğru; tek `SUSPECTED_HAZARD` bölge (çevre yarıçapı 0.54 m) hedefi içerir; global maliyet haritasında hedef 100; `hazard replans: lane 1`; tepki süresinden sonra yer gerçeği ayak izi hedefin üstünde **0 örnek**; "body in keep-out after reaction" 0.00 m²; keep-out 1.0 m², `completed`, geçerli / ulaşılabilir 8.32 / 8.48.
- Kalan: **gövde geçerli kanıtsız zeminde 0.56 m² > 0.5**. 14 hücrenin 11'i tek geçişte: dilim 2d'nin uzatılan şerit ucu alanın yanındaki kutuya (x 5.5–6.5, y 1.5–2.5) denk geldi, dilim 2a kuralı şeridi ters çevirdi (başlangıç alanın 2.5 m dışında, (-1.47, 2.45)) ve araç oraya taranmamış 4. şerit bandından gitti.
- Bulgu: anomali konumu belirsizliği gerçek hatadan küçük (0.20 < 0.30). Dedektör hedefi yalnız bir yandan sıyırdığında ağırlıklı merkez aracın geçtiği tarafa kayar. Bölge (0.54 m) hedefi yine kapsadı. Baran'a not (B4 belirsizliği tek taraflı geçişte dedektör algılama yarıçapını da içermeli).
- Düzeltmeler (eşikler değişmedi): `coverage.choose_lane` (uzatılan uç engele denk gelirse yalnız o uç normal ucuna döner); **geçiş maliyeti**: `rover_survey` global maliyet haritasına ikinci bir KeepoutFilter maskesi yayınlar (`/rover_survey/*`, özel ad alanı); poligon içinde henüz geçerli kanıtı olmayan ulaşılabilir hücreler 60 (≈ maliyet 152), geri kalanı -1; yalnız şerit başlangıcına ve yoklama yaklaşmasına giderken açık, şerit sürülürken ve tarama bitince kapalı. Ön deney (Humble `nav2_costmap_2d` 1.1.20, Gazebo'suz): maske 30/60 → 29/59, 100 → ölümcül, -1 → hücre değişmez, **0 → bilinmeyen hücre boş olur**; bu yüzden tehlike maskesi de bölge dışında artık -1 (önce bölge çevresindeki bilinmeyen zemini planlayıcıya boş gösteriyordu).

### Deneme 3 — FAILED (ölçüm tanımı ve kapanış; davranış geçti)

781 s duvar.

- Geçenler: anomali hata **0.12 m** (n 13, güven 0.81); bölge hedefi içerir; hedef 100; replan; yer gerçeği 0 örnek; keep-out içinde 0.00; **gövde geçerli kanıtsız zeminde 0.24 m²** (0.56'dan); `completed`.
- Kalan 1: geçerli / ulaşılabilir 8.12 / 8.40 = 0.967 < 0.98, bilinmeyen 0.00. Fark, keep-out bölgesinin dışında kalan `SUSPECTED_HAZARD` hücreleri (0.28 m²): taranmış, belirti görülmüş zemin. Ölçüt hedefsiz alan için yazılmıştı. **Gerekçeli ölçüm revizyonu**: taranmış pay = (geçerli + bölge dışı şüpheli) / ulaşılabilir; eşik 0.98 aynı.
- Kalan 2: kapanışta `bt_navigator` -6 (SIGINT sonrası "feedback publisher is invalid", Humble rcl_action yarışı; `behavior_server` için zaten aynı imzayla tolere ediliyordu). Aynı dar istisna `bt_navigator`'a genişletildi.
- Açık tasarım notu: ızgara şüpheli hücreleri dedektör ayak izi diskiyle (0.5 m) işaretler ve bölgeden geniştir; araç bölge dışındaki şüpheli hücrelere girebilir. Kanıt gösterimi ile keep-out sınırı arasındaki bu fark R14 sonraki dilimde ele alınmalı (Zeynep: harita gösterimi; Baran: B4 bölge yarıçapı).

### Deneme 4 — **PASSED (3/3)**, kabul kanıtı

`feature/hazard-r14-keepout` `5284189` (geçiş maliyeti, şerit ucu geri dönüşü, -1 maske, düzeltilmiş ölçüm); her tekrar temiz konteyner yeniden başlatmasıyla; her tekrar 1/1 test + kapanış kontrolü OK, EXIT 0.

| Tekrar | Süre (duvar) | Anomali hatası / belirsizlik / n | Bölge çevre yarıçapı | Hedefte global maliyet | Tepkiden sonra ayak izi hedefte | Keep-out içinde gövde | Gövde geçerli kanıtsız zeminde | Keep-out | Taranmış / ulaşılabilir | Sonuç |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 650 s | 0.11 m / 0.20 m / 11 | 0.57 m | 100 | 0 örnek | 0.00 m² | 0.24 m² | 0.9 m² | 1.000 (bölge dışı şüpheli 0.20 m²) | `completed` |
| 2 | 672 s | 0.11 m / 0.20 m / 10 | 0.56 m | 100 | 0 örnek | 0.00 m² | 0.24 m² | 0.9 m² | 1.000 (0.32 m²) | `completed` |
| 3 | 744 s | 0.12 m / 0.20 m / 12 | 0.57 m | 100 | 0 örnek | 0.00 m² | 0.24 m² | 0.9 m² | 1.000 (0.16 m²) | `completed` |

- Her tekrarda: tek anomali (güven 0.63–0.82 < 1, kaynak etiketi geçici üretici), tek `SUSPECTED_HAZARD` bölge hedefi içerir, `hazard replans: lane 1`, operatör onayı yok, route-unreachable 0, ayrıntıda "safe / clear" yok.
- Hipotezin 5 maddesi de geçti (madde 4'teki taranmış pay deneme 3'teki gerekçeli ölçüm tanımıyla; eşik aynı).
- Sınır: tek hedef, tek geometri; belirsizlik tek taraflı geçişte gerçek hatadan küçük kalabiliyor (deneme 2); bölge dışı şüpheli hücreler açık tasarım notu.

### Deneme 5 — FAILED (test, madde 7 revizyonunu izlemiyordu; davranış geçti)

R14 bölge tepkisi kodu (`21a7a6a`: büyüme toleransı, şişirilmiş maske, kendi izinden geri, madde 7 sınıflaması), EXP_SURVEY_003 kabul 1 zinciriyle (r14k1–3), 3 tekrar.

| Tekrar | Süre | Anomali hatası / n | Keep-out içinde gövde | Gövde geçerli kanıtsız zeminde | Bölge-engelli | Sonuç |
| --- | --- | --- | --- | --- | --- | --- |
| r14k1 | 724 s | 0.17 m / 18 | 0.00 | 0.08 m² | 0.1 m² | `partial` |
| r14k2 | 644 s | 0.14 m / 16 | 0.00 | 0.08 m² | 0.1 m² | `partial` |
| r14k3 | 633 s | 0.14 m / 15 | 0.00 | 0.08 m² | 0.1 m² | `partial` |

- Davranış: tek anomali bölge içinde, hedefte maliyet 100, tepkiden sonra ayak izi hedefte 0 örnek, keep-out içinde gövde 0.00, bilinmeyen 0.00, `hazard replans: lane 1`.
- Başarısızlık: test `completed` bekliyordu. Madde 7 sınıflaması bölgenin yanındaki 0.1 m²'yi "yalnız bölgeden geçerek ulaşılabilir" sayıp `partial` (gerekçe ayrıntıda) verdi. ADR, `test_sim_survey`'i koşudan önce revize etmiş ama bu testi atlamıştı. Revizyon: aynı kural; `partial` yalnız bu nedenle (bilinmeyen + bozuk ≤ %2, route-unreachable 0, gerekçe ayrıntıda), yoksa `completed`. Diğer eşikler değişmedi. Taranmış pay ölçütü bu koşularda değerlendirilemedi (önceki assert'te durdu); deneme 6'da ölçülür.
- Bulgu: bölge çevresinde dedektörün gövde + pay bölgeye değmeden üstüne gelemediği bir şerit hep kalır. Bölge alan içindeyse tarama artık her zaman gerekçeli `partial` biter (madde 7'nin sonucu, sahip incelemesi için not).

### Deneme 6 — FAILED (r14m3: şerit ucunda 5 dakika takılma)

`6f7015d` (deneme 5 revizyonu + geri çıkıştan önce hizalanma, yaklaşma zemininden çıkış), EXP_SURVEY_003 kabul 2 zinciri (r14m1–3).

| Tekrar | Süre | Anomali hatası / n | Keep-out içinde gövde | Gövde geçerli kanıtsız zeminde | Bölge-engelli | Taranmış / ulaşılabilir | Sonuç |
| --- | --- | --- | --- | --- | --- | --- | --- |
| r14m1 | 725 s | 0.12 m / 11 | 0.00 | 0.08 m² | 0.04 m² | 1.000 | `partial` (madde 7), test OK |
| r14m2 | 734 s | 0.12 m / 12 | 0.00 | 0.08 m² | 0.04 m² | 1.000 | `partial` (madde 7), test OK |
| r14m3 | 1354 s | 0.24 m / 19 | 0.00 | **0.64 m²** (> 0.5) | 0.04 m² | — | **FAILED** |

- r14m3: şerit 1'in ucu (5.47, 0.35) poligonun 1 m dışında, büyük kutunun (5.5–6.5, 1.5–2.5) köşesine 1.17 m. Şerit kutu haritaya girmeden planlanmıştı; şerit 2 aynı anda yeni haritayla 3.75'te kesildi. Ama şerit 1'in ucu sürüş sırasında yeniden denetlenmedi. Uçta yerinde dönüşte RPP 1396 kez "collision ahead" verdi; Nav2 bekleme ve geri gitme kurtarmalarıyla aracı 5 dakika taranmamış zeminde gezdirdi. Sonuç: 11 başarısız hedef. Aynı konum r14m1/m2'de dar farkla döndü.
- Revizyon (`508c6a7`): dönüş noktası olan Nav2 hedeflerinin dönüş diski sürüş sırasında denetlenir, şerit yeniden bölünüp bulunulan yerden sürdürülür (EXP_SURVEY_003 kabul 2 sonrası revizyon). Deneme 7 = kabul 3 (r14n1–3), eşikler aynı.

### Deneme 7 — **PASSED (3/3)**, kabul kanıtı

`c42f082` (deneme 6 revizyonu + hep açık dönüş denetimi `2deecec` + boşluk turunda dedektör beklemesi). EXP_SURVEY_003 kabul 3 zinciri (r14q1–3), eşikler deneme 5–6 ile aynı. Ara zincirler r14n (denetim devreye girmedi) ve r14p (sütun taraması 5 s'de durdu) bitmeden durduruldu; r14p1 hazard koşusu geçmişti (629 s, taranmamışta gövde 0.12).

| Tekrar | Süre | Anomali hatası / n | Keep-out içinde gövde | Gövde geçerli kanıtsız zeminde | Bölge-engelli | Taranmış / ulaşılabilir | Sonuç |
| --- | --- | --- | --- | --- | --- | --- | --- |
| r14q1 | 643 s | 0.12 m / 12 | 0.00 | 0.08 m² | 0.08 m² | 1.000 | `partial` (madde 7), test OK |
| r14q2 | 610 s | 0.12 m / 11 | 0.00 | 0.16 m² | 0.08 m² | 0.995 | `partial` (madde 7), test OK |
| r14q3 | 624 s | 0.16 m / 17 | 0.00 | 0.20 m² | 0.08 m² | 1.000 | `partial` (madde 7), test OK |

- Üç tekrarda da tek anomali bölgenin içinde, hedefte maliyet 100, tepkiden sonra ayak izi hedefte 0 örnek, route-unreachable 0.0, bilinmeyen ≤ 0.04 m².
- r14q2 ve r14q3'te şerit 1 ucu kutunun yanında `map_replan` ile bırakıldı ve şerit bulunulan yerden sürdürüldü (`goals: map_replan 1`). r14m3'teki 5 dakikalık takılma yinelenmedi; süreler 610–643 s.
- Açık not (sahip incelemesi): sürdürülen şeridin yeni ucu poligon içindeyse araç o uçta taranmamış hücrelerin üstünde döner (r14p1'de (3.71, 0.37)'de 1 hücre). Ölçüt içinde (≤ 0.5 m²), ama kanonik madde 3'ün bir gevşetmesidir.

### R9 regresyonu — harita arşivi denetimiyle (2026-11-23), **PASSED (3/3)**

`feature/gateway-r9-anomalies` `e1b3b74` (R14 `dff9fbc` + R9 Gateway anomali köprüsü + R13 görev başına harita arşivi). Eşikler deneme 7 ile aynı; ek denetim (ADR "R13 Görev Başına Harita Arşivi"): tarama bitince arşiv oluşur, beş katman (`hazard_zones`, `map`, `points`, `survey_state`, `traversability`) tamdır, manifest sağlamaları doğrulanır ve kanıt ızgarası son yayınla aynıdır.

| Tekrar | Süre | Anomali hatası / n | Keep-out içinde gövde | Gövde geçerli kanıtsız zeminde | Bölge-engelli | Arşiv noktaları | Sonuç |
| --- | --- | --- | --- | --- | --- | --- | --- |
| r9h1 | 641 s | 0.14 m / 16 | 0.00 | 0.12 m² | 0.08 m² | 93 876 | `partial` (madde 7), test OK |
| r9h2 | 641 s | 0.11 m / 10 | 0.00 | 0.08 m² | 0.08 m² | 102 811 | `partial` (madde 7), test OK |
| r9h3 | 638 s | 0.11 m / 11 | 0.00 | 0.08 m² | 0.08 m² | 102 834 | `partial` (madde 7), test OK |

- Aynı kodla EXP_SURVEY_001/003 (r9s1: nominal `completed` 12/12 m²; büyük kutu 1950 s `completed`, sütun 1166 s `partial` madde 7, küçük kutu 1005 s `completed`) ve EXP_SURVEY_004 (r9s1: 332 s `completed`; tam bozulma `partial`) geçti. Aynı tarama MQTT üzerinden EXP_GATEWAY_001'de 3/3 geçti.



- Simülasyondur; dedektör performansı, güvenlik veya temizlik iddiası değildir. Anomali, onaylanmış mayın değil, şüpheli belirtidir; bölge dışındaki zemin "güvenli" sayılmaz.
