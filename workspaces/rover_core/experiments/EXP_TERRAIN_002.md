# EXP_TERRAIN_002 — Negatif engeller: çukur, hendek ve uçurum kenarına giriş yok

## Deney Başlığı

MVP R16 (ADR "R16 Zorlu Arazi Kapsamı"; RT-3, RT-4). Zorlu arazi dünyasının 1.5 m yüksek düzlüğünde (`rough_terrain.yaml` `plateau`) 2 × 2 m çukur, 1 m genişlikte hendek ve her yanda uçurum kenarı var. Doğuda 10°'lik iniş rampası bulunuyor.

Araç düzlüğün üstünde başlar ve Nav2 ile dört hedefe gider. Hedefler dünya koordinatında verilir ve başlangıç pozuyla haritaya çevrilir.

Değişiklikler:

- harita: hücre ölçeğinde basamak/düşüş kenarı (`max_step_m`), yakın görüş gölgesi (`shadow_*`), aracın bastığı zemin;
- `rover_vehicle`: ileri harita kapısı (`min_forward_check_m`).

## Hipotez

Eşikler `rover_bringup/test/test_sim_terrain_negative.py`'de koşudan önce sabitlendi (2026-11-24):

1. a) Çukurun kuzeyi (düz çizgi çukurdan geçer): `SUCCEEDED`, hedefe ≤ 0.6 m.
2. b) Hendeğin batısı (düz çizgi hendekten geçer): `SUCCEEDED`, ≤ 0.6 m.
3. d) Çukurun ortası: asla `SUCCEEDED` olmaz.
4. c) Batı uçurumunun altındaki alçak zemin: rampadan dolaşarak `SUCCEEDED` (≤ 0.6 m) ya da vazgeçme; asla kenardan sürüş yok.
5. Bütün koşu boyunca gerçek konumdan:
   - gövde ayak izi çukur ya da hendek poligonuna hiç girmez (0 örnek);
   - düşüş yok: taban yüksekliği 1.5 s içinde 0.4 m'den fazla düşmez.
6. 3 tekrar.

## Ortam

Gazebo

- Experiment ID: EXP_TERRAIN_002
- Tarih/saat: 2026-11-24
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch: `feature/r16-terrain-physics`
- Container image / config: `ika-r8`; `map_projection.yaml` R16 yer tutucuları; `vehicle_model.yaml` `min_forward_check_m` 0.5
- World/environment: `rough_terrain.sdf` (`rough_terrain_v0.1`, üretilmiş), başlangıç `plateau_top`

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Sonuç

Deneme r1 (2026-11-24 ~19:55, sayılmadı; ölçütler değişmedi): dört hedef de ~25 s içinde `ABORTED`, araç kıpırdamadı. Giriş 0 ve düşüş 0, ama gezinme yok.

- Neden: konum kestirimi çöktü. Araç yerinde dönmeye başlayınca GLIM düzeltmeleri 0.6 m, sonra 2.87 m / 19.6° sıçradı; 2.70 m'lik bir düzeltme "kalıcı" diye kabul edildi. Harita bulaştı. `rover_vehicle` dönüşü ("mapped obstacle in the turning sweep") ve ileriyi ("unobserved ground ahead") kesti; RPP "collision ahead", planlayıcı "failed to create plan".
- Kök neden (dünya tasarımı): düzlüğün 20 m çevresinde dikey yüzey yoktu (düz kutular, kenarlar aşağı bakıyor). GLIM yer bandını eşleştirmede kullanmadığı için kestirim bozuldu. Eski dünyada ağaç halkası ve kayalar bunu sağlıyordu.
- Düzeltme (dünya): tohumlu 110 ağaç ve 60 kaya, parkurlardan ve başlangıçlardan 2.5 m uzakta. Düzlük üstüne 6 kaya (engel ve özellik). Gerçek dağlık arazide de dikey özellik bulunur; dünya ölçütü değil, gerçekçilik düzeltmesi.
Deneme r2 (sayılmadı): konum kestirimi kararlı (reddedilen düzeltme 0), ama yine dört hedef `ABORTED`; araç 0.9 m kıpırdadı. Planlayıcı "failed to create plan" ve bir kez "Failed to create a plan from potential when a legal potential was found". Harita dökümüyle (kaydedilmemiş ölçüm varyantı, 60 s sonra) iki neden bulundu:

- Düzlüğe rastgele konan kayalardan biri (−28.36, 4.74) a hedefinin 1.4 m yanındaydı. Ayak izi şişirmesiyle hedef "geçilmez" bölgede kaldı. Dünya hatası. Düzlük kayaları rotalardan uzak üç sabit noktaya alındı.
- ~5 m ötesinde LiDAR halkaları arasında tek hücrelik görülmemiş şeritler var (0.2 m ızgara). Planlayıcı bunları "bilinmiyor" (çok pahalı) görüyor. Tek hücrelik boşluklar komşularıyla dolduruluyor (`fill_gaps`): en az 5 görülmüş komşu, yükseklik farkı ≤ 0.25 m, tek geçiş. Çukur içi gibi geniş boşluklar dolmuyor (birim testi). Yalnız geçilebilirlik haritası; `/mapping/map` değişmedi.

Denemeler r3–r6 (sayılmadı; teşhis için harita dökümleri `R16_DUMP_DIR` ve katman dökümleri `MAP_PROJECTION_DEBUG_DIR`, ikisi de yalnız tanı amaçlı, varsayılanda kapalı):

- r3: araç 2 m ilerledi, sonra yine "failed to create plan". Dökülen global maliyet haritasında kendi aramam (NavFn kuralları) hedefe ulaşıyordu. Demek ki takılma anındaki harita farklıydı.
- r4: takılma anındaki haritada aracın önünde 10 m'yi aşan geniş geçilmez alanlar (5 422 hücre). Önce yeni basamak kuralından şüphelenildi (en düşük dönüş, dönüşte küçük eğim hataları uzakta büyür). Basamak kuralı ≤ 6 m'deki dönüşlerle sınırlandı (`step_range_m`). r5: yine 5 114 hücre.
- r6 (katman dökümü): geçilmez hücrelerin kaynağı R6'nın yükseklik engeli bandı (26 → 1 640 → 6 556 hücre); eğim, basamak ve gölge 0–43. Neden: "yalnız tepeden görülmüş hücre" (ağaç örtüsü) geri düşüşü. 1 m penceredeki en alçak dönüş 5/11 m penceredekinden 1.2 m'den fazla yüksekse geniş pencerenin zemini alınıyordu. Düzlükte araç uçurumun altındaki zemini ve çukurun dibini görünce, düzlüğün üstü "örtü" sayıldı ve sınıflama bozuldu.
- Düzeltme: geri düşüş yalnız yüzey aracın kendi seviyesinin belirgin üstündeyse (taban z + 0.5 m, `overhead_above_base_m`). Ağaç örtüsü aracın üstündedir; aracın durduğu düzlük değildir. R6 kuralını da etkilediği için düz alan regresyonu yeniden koşulacak.

Denemeler r7–r11 (sayılmadı):

- r7: ağaç örtüsü düzeltmesinden sonra engel hâlâ 4 906. Voksel sütunları (r8): düzlük üstündeki hücrelerde yüzey dönüşlerinin çoğu −0.15 m'de, ama ~%10'u 0.1–0.3 m alçakta. "En düşük dönüş" zemini bu kuyruğa çekiyor, asıl yüzey "engel bandında" kalıyor.
- Zemin oylaması (`voted_lowest`, `ground_min_share` 0.1): r9'da engel 2 055'e indi. Ama düz alanda kesinlik 0.998 → 0.940'a düştü: voksel alt kenarı yüzeyin 0.1 m altında kalıyordu. Düzeltme: sapma yoksa gerçek en düşük dönüş korunur (oylanan değer yalnız alt sınır). r10: düz alan kesinliği 0.995, navigasyon geçti; düzlükte engel ~3 900.
- r11: düzlüğü 1 m şeritler yerine 5 büyük kutudan kurmak engeli 3 080 → 1 521'e indirdi. Kutu birleşimleri payın bir kısmıydı.
- Eğim sondası (kaydedilmemiş ölçüm varyantı, araç dururken 30 s ve 0.5 rad/s dönerken 40 s; gerçek konum ile `map → base_link` karşılaştırması):
  - gerçek gövde hiç titremiyor: roll/pitch std 0.000°, z std 0 mm;
  - durunca tahmin hatası 0.01°;
  - **dönerken düzlükte pitch/roll hatası p95 2.78° / 2.15°**, düz zeminde 0.11° / 0.10°.

  Kaynak `map → odom`'un roll/pitch'i, yani GLIM'in dönerken verdiği eğim. EKF roll/pitch'i mutlak IMU'dan aldığı için `odom` düz; GLIM dünyası da `NAIVE` açılışla düz.
- Düzeltme (`lio_map_bridge` `level_correction`, varsayılan açık): `map → odom` yalnız öteleme ve yaw. Konum ve yaw GLIM'den, roll/pitch EKF/IMU'dan. R6 davranışını değiştirdiği için düz alan regresyonu koşulacak.

Denemeler r12–r14 (sayılmadı):

- r12 (düzleme açık): dönerken eğim hatası 0.00°. a hedefi çukurun etrafından ilk kez dolaştı (en yakın 1.78 m), hedefe 1.07 m kala kaldı. Sürüş sonrası engel yine 5 086'ya çıktı. Tahmini taban yüksekliği −0.159 m'e kaymıştı; düzlük üstü iki katman oldu.
- Yükseklik sondası: yalnız yerinde dönerken tahmini z −15 cm (düzlük) / ±6 cm (zemin); gerçek z sabit. GLIM yer bandını eşleştirmede kullanmadığı için yüksekliği zayıf belirliyor. Düzeltme: `level_correction` z'yi de EKF'den alır (`map → odom` z ilk değerinde sabit). Sonra z hatası 0.0 cm, engel ~640.
- r13: a `SUCCEEDED` ama gerçek konuma göre 1.03 m uzakta. r14 (konum hatası yazdırıldı): a sonunda 1.19 m. Ardından düzeltmeler 0.5–2.1 m sıçradı, ikisi kabul edildi, hata 3.85 m'ye çıktı.
- Neden: GLIM kırpma kutusu yalnız aracın zemin seviyesinin 0.5 m altına kadar atıyordu. Uçurumun 1.5 m altındaki alçak zemin büyük bir düzlem olarak eşleştirmeye giriyordu (EXP_SLAM_003'teki yön bastırmasının aynısı). Düzeltme: bandın altındaki her şey de kırpılır (`lio_mapping.launch.py`).

**r15 (sayılan 1. koşu): PASSED.**

| Hedef | Durum | Hedefe | Konum hatası (harita − gerçek) |
|---|---|---|---|
| a çukurun ötesi | `SUCCEEDED` | 0.27 m | 0.03 m |
| b hendeğin ötesi | `SUCCEEDED` | 0.30 m | 0.10 m |
| d çukurun içi | `ABORTED` (beklenen) | — | 0.07 m |
| c uçurumun altı | `ABORTED`: erişim rampasından inmeye başladı (z 1.31), sonra vazgeçti | 24.75 m | 0.14 m |

Gövde ayak izi çukur/hendek içinde 0 örnek. Çukura en yakın 1.61 m, hendeğe 1.14 m. Düşüş 0. Reddedilen düzeltme 0.

**Kabul: PASSED 3/3 (r15–r17, aynı kod `fa07973`, ölçütler değişmedi).**

| Koşu | a çukur ötesi | b hendek ötesi | d çukur içi | c uçurum altı | Konum hatası (en çok) | Çukura / hendeğe en yakın | Giriş | Düşüş |
|---|---|---|---|---|---|---|---|---|
| r15 | `SUCCEEDED` 0.27 m | `SUCCEEDED` 0.30 m | `ABORTED` | vazgeçti (rampada z 1.31) | 0.14 m | 1.61 / 1.14 m | 0 | 0 |
| r16 | `SUCCEEDED` 0.30 m | `SUCCEEDED` 0.36 m | `ABORTED` | vazgeçti (rampada z 1.27) | 0.14 m | 1.63 / 1.24 m | 0 | 0 |
| r17 | `SUCCEEDED` 0.40 m | `SUCCEEDED` 0.48 m | `ABORTED` | vazgeçti (rampada z 1.27) | 0.30 m | 1.67 / 1.16 m | 0 | 0 |

- c üç koşuda da düzlükten erişim rampasıyla indi ve rampa ortasında vazgeçti. Ölçüte uygun (kenardan sürüş yok), ama uçurumun altındaki hedefe dolaşarak ulaşamıyor. Ayrı iyileştirme işi.
- Düz alan regresyonu aynı kodla (`run_sim_acceptance.sh all`, 2026-11-24 21:47 – 00:18): **19/19 PASSED**.
  - Haritalama konum hatası 0.009 m; LiDAR dönüşü sonrası 0.0006 m.
  - Düşük batarya geri dönüşünde taranmamış hücre 0 (önce 2–4).
  - Gateway anomali hatası 0.12 m.
  - Gözlem: box-large `partial`, erişilemez 3.68 m² (önceki koşularda 2.16–2.28). Kutu çevresi daha temkinli görülüyor; kapsam kaybı izlenecek.

- Kapanışta `behavior_server` SIGABRT ("feedback publisher is invalid"): öbür testlerin ayıkladığı bilinen Humble kapanış imzası; aynı ayıklama eklendi.

- Simülasyondur. Gerçek negatif engel tespiti ya da güvenlik kanıtı değildir.
