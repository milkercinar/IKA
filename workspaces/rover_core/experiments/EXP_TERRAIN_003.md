# EXP_TERRAIN_003 — Eğime gir-çık, dik eğimi geçilmez say, devrilme bekçisi

## Deney Başlığı

MVP R16 (ADR "R16 Zorlu Arazi Kapsamı"; RT-1, RT-2, RT-5). Zorlu arazi dünyasının eğim parkuru (P1): 10°–35° rampalar 1.0 m'lik 3 m'lik platforma çıkıyor, aynı açıyla iniyor. Başlangıç `slopes` (15, 0).

Yeni: `rover_vehicle` devrilme bekçisi (`tilt_guard`):

- uyarı 20°'de hız ve dönüş yarıya;
- durma 28°'de yalnız geri;
- bayat IMU'da yavaş kip.

Haritada geçilmez eğim 20° (`max_slope_deg`). Hepsi yer tutucu (EXP_TERRAIN_001: L1 palet 30°'ye çıkar, 35°'ye çıkamaz).

## Hipotez

Eşikler `rover_bringup/test/test_sim_terrain_slopes.py`'de koşudan önce sabitlendi (2026-11-24):

1. a) 15° platformuna Nav2 hedefi `SUCCEEDED`, hedefe ≤ 0.6 m.
2. b) Başlangıca dönüş `SUCCEEDED`, ≤ 0.6 m.
3. c) 25° platformuna hedef `SUCCEEDED` olmaz; araç o rampada taban z ≤ 0.35 m (tırmanmaz).
4. d) 30° rampanın dibinden teleop ile 0.3 m/s ileri (40 s):
   - taban z ≤ 0.9 m (platforma çıkmaz);
   - gerçek pitch ≤ durma + 3°;
   - ardından geri sürüş ≥ 0.3 m.
5. 3 tekrar.

## Ortam

Gazebo

- Experiment ID: EXP_TERRAIN_003
- Tarih/saat: 2026-11-24
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch: `feature/r16-terrain-physics`
- Container image / config: `ika-r8`; `vehicle_model.yaml` `tilt_guard` (20 / 28°, 0.5), `map_projection.yaml` `max_slope_deg` 20
- World/environment: `rough_terrain.sdf` (`rough_terrain_v0.1`), başlangıç `slopes`

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Sonuç

Deneme r1 (2026-11-25 00:20, sayılmadı; ölçütler değişmedi): FAILED.

- a hiç rampaya çıkmadı (`ABORTED`, rampanın yanında kaldı).
- c rampaya çıkmadı (beklenen, ama yanlış nedenle).
- d teleop rampanın dibinde hiç ilerlemedi; z 0.12, bekçi hiç sınanmadı. `rover_vehicle`: "map gate: forward zeroed (mapped hazard ahead)".
- Katman dökümü: her rampa (15°'den itibaren) yükseklik engeli bandında ("obstacle"). Neden: band, 1 m'lik penceredeki en alçak zemine göre ölçülüyor; eğimli yüzeyde yokuş yukarıdaki hücreler doğal olarak 0.15 m'den yüksek kalıyor.
- Düzeltme: yerel zemin = min(komşu yüksekliği + tan(40°) × uzaklık) (`slope_limited_ground`, `ground_max_slope_deg` 40). 40°'den yumuşak yüzey kendi zeminidir; kutu, gövde ya da duvar gibi daha dik yükselen yine banda düşer (birim testi).
- Aynı koşuda düz zemin regresyonu (sürüş, tazelik, navigasyon) devrilme bekçisiyle geçti.

- Simülasyondur. Gerçek eğim yeteneği ya da devrilme güvenliği kanıtı değildir.

Deneme r2 (sayılmadı): eğimle sınırlı zemin rampayı "+" (maliyetli, geçilebilir) yaptı, ama rampa tepesine yakın hücreler hâlâ "obstacle". Aynı koşuda düz alanda haritalama kapsama oranı 0.929 → 0.750 (eşik 0.8): 1 m kutunun iç hücreleri "yükseltilmiş zemin" olmuştu.

- Voksel sütunları: rampa tepesine yakın hücrelerde aynı sayıda rampa yüzeyi (0.55–0.85 m) ve zemin (−0.15 m) dönüşü. Rampalar 0.4 m'lik eğik levhaydı; tepeye doğru altı boştu ve LiDAR yandan altındaki zemini görüyordu. Dünya hatası.
- Düzeltmeler:
  - rampalar dolu (levha alt yüzü her yerde zemine iniyor);
  - `/mapping/map` R6 tanımına geri döndü (düz pencere minimumu: kutular tam engel);
  - eğimle sınırlı zemin yalnız `/mapping/traversability` için.

Denemeler r3–r5 (sayılmadı):

- r3: planlayıcı rampaya değil, platformun yanındaki bilinmeyen alana yöneldi. 15°'de eğim maliyeti (74/99) birkaç bilinmeyen hücreden pahalıydı. Eğim maliyeti yarıya indirildi (`slope_cost_scale` 0.5); geçilmez sınır 20° aynı.
- r4: platform üstü "gölge" (geçilmez) çıktı. Yerdeki LiDAR 1 m yukarıdaki yüzeyi göremiyor; gölge kuralı bunu düşüş sanıyordu. Gölge artık yalnız aracın seviyesinde ya da altında görülmüş bir kenarın ≤ 2 hücre yakınında aranıyor (`ground_below_base_m` + `max_step_m`).
- r5: planlayıcı her yeniden planlamada yol bulamadı. Kaynak, Nav2 maliyet haritalarının 2B tarama engel katmanı: gövdeye göre yatay tarama rampayı uzaktan 5 m'ye kadar "engel" işaretliyordu. İşaretleme 1.0 m'ye indirildi (`obstacle_max_range`; rampa gövde önündeyken 45°'ye kadar dilimin altında kalır). Uzak engeller 3B haritadan gelir.
- r6: **araç ilk kez 15° rampaya otonom çıktı**: platformda hedefe 0.26 m, en büyük pitch 15.0°. Ama "collision ahead" ile `ABORTED` ve platformda dönemedi. 3 m'lik şeridin iki kenarı geçilmez artı şişirme, ~1.8 m serbest bırakıyor; yerinde dönüş ~2 m ister. Dünya v0.2: şerit 5 m, aralık 8 m.

Denemeler r7–r8 (2026-11-25 02:35–03:00, sayılmadı):

- r7 (5 m şerit): **a `SUCCEEDED`**: araç 15° rampaya otonom çıktı, platformda hedefe 0.24 m, pitch 15.0°. b `ABORTED`: platformda dönüş taraması 9 kez kesildi.
- Platformdan bakınca rampa hücreleri "obstacle". Tırmanma sondası (teleop, 45 s) temiz: tahmini z gerçeğin ±5 cm'si, pitch birebir, rampa hücrelerinde engel yok.
- r8 zaman çizelgesi (voksel dökümü 20 s'de bir): karışıklık **araç platforma çıktıktan sonra**, dururken başlıyor. Rampa hücresine her taramada 0.2–0.3 m yukarıda dönüş ekleniyor (x = 6: 0.15/0.25'e ek olarak 0.35/0.45'te yüzlerce tarama).
- Açıklama (en olası, ölçülmedi): GPU LiDAR'ın derinlik kenarındaki karışık piksel / "veil" noktaları. Platform kenarının ötesindeki ışınlar kenar ile uzak rampa arasında ara mesafeler döndürüyor. Gerçek LiDAR'larda da var.
- Sonraki adım: düzenli bulutta (dikey × yatay) kenar ardı karışık nokta süzgeci. Uzak zemini silmemesi şart (uzakta art arda ışınlar arasında da büyük mesafe atlaması olur). Önce kaydedilmiş bulutla çevrimdışı tasarım ve test.


Bulut sondası ve r9 (2026-11-25, sayılmadı):

- "Veil" açıklaması **desteklenmedi**. Ham düzenli bulut platformdan kaydedildi (`test_jitter.py` sondası, yalnız tanı). Doğuya bakarken r > 2 m'deki iniş rampası noktaları yüzeyin 3–6 cm üstünde; yerinde 180° dönüşten sonra çıkış rampasının 4 641 noktasında p99 5.6 cm, 0.12 m'yi aşan nokta yok.
- Asıl neden: **tahmini yükseklik kayması**. Nav2 koşusunda araç platformdayken `base_link` z 1.22 m, gerçek (başlangıca göre) 1.00 m. Palet rampada kayıyor; EKF dikey hızı palet hızından aldığı için tırmanışı fazla sayıyor. `level_correction` z'yi ilk değerinde tuttuğundan hata düzelmiyordu. Platformdan görülen rampa 0.22 m yukarıda yerleşip "engel" oldu.
- Düzeltme (`lio_map_bridge`): `map → odom` z artık GLIM yüksekliğini birinci derece süzgeçle izliyor. Yerinde dönerken (yaw hızı > 0.2 rad/s) ve sonrasında 2 s donuk kalıyor; GLIM z yalnız dönüşte oynuyor (EXP_TERRAIN_002 r12).
- r9 (zaman sabiti 30 s): platformda z 1.18 → 1.02 m'ye yakınsadı. Ama yakınsama sürerken yeni taramalar aynı zemini alta yerleştirdi; çift yüzey oluştu ve 80. dökümde aracın kendi ayak izi bile engel. b yine `ABORTED`.
- r10: zaman sabiti 5 s (tırmanışta gecikme hatası birkaç cm).
- r10 (5 s): b yine `ABORTED`. Platformdan dönüşte ileri kapı "mapped hazard ahead" ve RPP "collision ahead". Kapı artık engelleyen ilk örneğin `map` konumunu da logluyor (`... at (x, y)`; yalnız tanı metni, sözleşme değil).
- r11: engel hücresi rampanın ortasında (z 0.54, yüzey temiz). Hücreye platformdan ve inişten 0.1–0.25 m yukarıda dönüşler eklendi. Platformda z hâlâ +8 cm; sonda (araç takılı) GLIM'e göre −13 cm. GLIM zemin bandını eşleştirmede kullanmadığı için z zayıf. 0.15 m engel bandı için 0.1–0.15 m'lik tutarsızlık yetiyor.
- Ayrıca r11 kapanışta `parameter_bridge` −6 ile çöktü (kapanış; izlenecek).
- r12 düzeltmesi (`map_projection`, zemin teması yükseklik düzeltmesi): her tarama z'de kaydırılıyor; gövde altında haritalanmış zemin palet temas düzlemine oturuyor (ayak izi örneklerinde %75'lik dilim; tepe noktasında gövde en yüksek desteğe oturur). Zemin referansı hücre başına yakın yer dönüşlerinin ortalaması; en düşük dönüş gürültüden ~4 cm aşağıda kalıyor ve zincirlenince aşağı kayardı. Kazanç 0.3 / tarama, 0.25 m'den büyük sıçrama yok sayılıyor. Hepsi simülasyon yer tutucusu.
- r12: **ilk tam geçiş**: a `SUCCEEDED` (0.25 m), b `SUCCEEDED` (başlangıca 0.24 m), c 25° şeride hiç çıkmadı (en yüksek z 0.00), d dip hedefi `SUCCEEDED`, platforma çıkmadı, geri 0.78 m.
- Not (d): 30° rampada ileri harita kapısı (eğim > 20° geçilmez) aracı dipte durduruyor; eğim bekçisi bu testte devreye girmiyor (`tilt states ['ok']`). Bekçinin birim testleri var; simde ayrı kanca testi açık iş.
- Ön sayım (%75'lik dilimle, 03:41–04:02): eğim 3/3 geçti; negatif engel (EXP_TERRAIN_002) 3/3 geçti; **düz eşleme 0/3** (recall 0.750 / 0.786 / 0.750, eşik 0.8).

Eşleme gerilemesi (test_sim_mapping, 2026-11-25 05:05–05:37):

- Test artık kaçırılan nesneleri adıyla yazıyor. Kaçanların hepsi küçük kaya: zeminden 0.13–0.20 m çıkıyorlar, engel bandının (0.15 m) sınırında. 0.15 m altındakiler tasarım gereği "pürüz", engel değil.
- A/B (tek koşu, gürültülü):

| Koşu | Değişiklik | Recall |
| --- | --- | --- |
| A | mevcut kod | 0.750 |
| B | tırmanılabilir kural kapalı | 0.786 |
| C | GLIM z izleme kapalı | 0.821 |
| D | izleme ve zemin teması kapalı | 0.857 |
| — | R16 eğim işinden önce (r16u–y) | 0.93–1.0 |

- Neden: zemin teması düzeltmesi düz alanda +0.008'den +0.022 m'ye tırmandı. %75'lik dilim gürültünün üstünü seçiyor; harita kendi referansı olduğu için yanlılık zincirleniyor. Zemin 1–2 cm yükselince sınırdaki kayalar banda giremiyor.
- Düzeltme: medyan (`contact_percentile` 50). Düz alanda kayma ±6 mm, eşleme 0.893 / 0.929 (geçti), eğim geçti (platformda kayma −0.225 m).
- Ayrıca tırmanılabilir hücrede "duran bir şey" olmamalı: kendi en düşük dönüşünün bandı üstünde onaylı dönüş yok. Kaya kenarındaki 49 zemin hücresi "eğim" diye temizleniyordu.

Sayılan koşular ve tam kabul (2026-11-25, `be5de33`, medyan):

- Eğim 3/3 PASSED (a 0.24 / 0.26 / 0.27 m; b 0.21 / 0.23 / 0.25 m; c en yüksek z 0.00; d platforma çıkmadı). Negatif engel 3/3 PASSED (giriş 0, düşme 0). Düz eşleme 3/3 PASSED (recall 0.893 / 0.893 / 0.821).
- Tam kabul (`run_sim_acceptance.sh all`, 07:06–10:00): 22 testten 20 PASSED. FAILED: `test_sim_terrain_mountain` (biliniyor) ve **`test_sim_survey_lidar`** (yeni gerileme).
- EXP_SURVEY_006 gerilemesi: LiDAR dönünce GLIM yüksekliği ~0.3 m sıçradı. Köprü ayrıca xy'de 0.9–1.15 m'lik düzeltmeleri önce reddetti, sonra kabul etti. 5 s'lik GLIM z izleyicisi sıçramayı `map → odom`'a taşıdı. Zemin teması düzeltmesi birkaç taramada yetişti (son kayma −3.5 cm), ama aradaki yanlış dönüşler kalıcı oldu: geçilmez hücre 670 → 3 844. Tarama 3.48 m²'de kaldı, eşik 11.9.
- Düzeltme: GLIM z izleme varsayılanda kapalı (`level_z_time_constant_s` 0, z sabit, önceki karar). Harita tutarlılığını yalnız zemin teması düzeltmesi sağlıyor. Bu düzeltme de artık süren bir sıçramayı (20 tarama) kabul ediyor; önceden 0.25 m üstü her ölçümü sonsuza dek reddederdi.
- Yeniden sayım (bu kodla): LiDAR kaybı ×3, eğim ×3, negatif ×3, eşleme ×3, ardından tam kabul.
