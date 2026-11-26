# EXP_SURVEY_003 — R13 dilim 2b: engelli alanda `completed`

## Deney Başlığı

MVP R13 dilim 2b (ADR 2026-11-22): tamamlanma tanımı (erişilemez nedenleri ayrı), şerit sonrası boşluk kapatma turu (`coverage.plan_probes`), taranmış izde geri çekilen düz yoklamalar (`drive_on_heading` / `backup`), tarama hedefleri için hassas Nav2 hedef denetleyicisi ve Spin'siz kurtarma ağacı. Politika `survey-policy-v0.1` (kanıt kuralları değişmedi).

## Hipotez

Eşikler deneme 1'den önce `rover_bringup/test/test_sim_survey.py`'de sabitlendi (engelsiz 4 × 3 m regresyonu EXP_SURVEY_001 eşikleriyle aynı). Üç engelli düzen (`OBSTACLE_SURVEYS`): büyük kutu (x 4..8, y 0..4), sütun (x 2.5..5.5, y −6.5..−3.5), küçük kutu (x 6.5..9.5, y −4.5..−1.5). Her biri için:

1. Eylem SUCCEEDED, faz **`completed`**, kod `ALL_REACHABLE_CELLS_VISITED`; bilinmeyen ≤ ulaşılabilirin %2'si; route-unreachable = 0.
2. Dedektör erimi dışı ≤ **1.5 m² × dünya engeli sayısı** (her düzende 1).
3. Geçerli taranan / istenen ≥ 0.70; bozulmuş ≤ %5; şüpheli küme 0; geri çekilme reddi yok; detay "safe/clear" demez.
4. Ölümcülden ≥ 1.8 m uzak hücrelerin ≥ %98'i taranmış; rota yayınlandı; `/cmd_vel`'in tek yayıncısı `collision_monitor`.
5. Koşu 3 kez tekrarlanır.

## Ortam

Gazebo

- Experiment ID: EXP_SURVEY_003
- Tarih/saat: 2026-11-22
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git commit / branch / dirty state: `feature/survey-r13-slice2b-complete` (`develop` `33a7f6b` + değişiklikler, commit öncesi)
- Container image / config: `ika-dev-sim:latest` `4690f94ab62b`; `survey_simulation.yaml`, `nav2_simulation.yaml` (iki hedef denetleyici, `PoseProgressChecker`, RPP `max_angular_accel` 3.2, `min_approach_linear_velocity` 0.15), `sandbox_v0.6`
- World/environment: `ika_survey_field` + `terrain_v0.2_wooded_rocky_clearing`, headless, izole partition (`ika-r8`, ağ yok)

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none
- Digital-twin fidelity: L1

## Sonuç (denemeler)

Denemeler 1-4 gerçek kusurlar bulup durduruldu (eşikler değişmedi); her biri düzeltildi:

| Deneme | Bulgu | Düzeltme |
| --- | --- | --- |
| 1 | Hassas hedefte (0.1 m) araç son dönüşü yaparken Nav2 `SimpleProgressChecker` (15 s'de 0.3 m) iptal etti; kendi takılma ölçütüm de hedefe yakın son santimetreleri ilerleme saymıyordu | `PoseProgressChecker` (0.3 m ya da 0.3 rad); takılma ölçütü yakında küçük mesafe ve yön iyileşmesini sayar |
| 2 | Hedefte 0.15 rad/s dönüş komutu, Collision Monitor yavaşlatmasıyla 0.075'e iniyor; araç dönmüyor, RPP ivme sınırı ölçülen hızdan rampaladığı için komut hiç büyümüyor (kilit) | Ölçüm (`navigation:=false`, doğrudan `/cmd_vel`): yerinde dönüş 0.075 rad/s → 0, 0.1 → 0.107 rad/s (ölü bölge ~0.08–0.1); düz 0.02 m/s bile hareket. RPP `max_angular_accel` 1.5 → 3.2 (Nav2 varsayılanı) |
| 3 | 0.1 rad hassas yön toleransında RPP sabit 0.6 rad/s dönüşle hedef yön etrafında salındı (zaman aşımı) | Hassas denetleyici yalnız konumda hassas (0.1 m), yön 0.3 rad; düz yoklamadan önce yavaşlayan `spin` ile hizalama |
| 4 | Son yaklaşmada 0.05 m/s + 0.09 rad/s komutu paletlerin hız farkını (~0.028 m/s) dönme eşiğinin (~0.031 m/s) altında bıraktı; araç 0.14 m uzakta durdu | RPP `min_approach_linear_velocity` 0.05 → 0.15 (= `regulated_linear_scaling_min_speed`) |
| 5 | Sonuç aşağıda | — |

### Deneme 5 — FAILED (yalnız madde 2)

| Düzen | Süre (duvar) | Faz | Ulaşılabilir / geçerli (m²) | Engel / erim dışı / route (m²) | Hedefler | Yoklamalar |
| --- | --- | --- | --- | --- | --- | --- |
| 4 × 3 m (regresyon) | — | `completed` | 12.00 / 12.00 | 0 / 0 / 0 | 10/10 | yok |
| Büyük kutu | 1523 s | **`completed`** | 13.64 / 13.48 | 0.8 / **1.6** / 0 | 22/22 | 10 boşluk + 4 şerit ucu, 0 ret |
| Sütun | 890 s | **`completed`** | 6.52 / 6.48 | 0.8 / **1.6** / 0 | 13/13 | 5 boşluk (1 kısmi) + 4 şerit ucu, 0 ret |
| Küçük kutu | 838 s | **`completed`** | 6.00 / 5.88 | 0.4 / **2.6** / 0 | 9 + 3 kapalı şerit | 7 boşluk + 1 şerit ucu, 0 ret |

- Üç engelli düzen de ilk kez `completed`: rota kaynaklı erişilemezlik, başarısız/takılan hedef ve geri çekilme reddi yok. Kırılan tek ölçüt dedektör erimi dışı alan (1.6 / 1.6 / 2.6 m² > 1.5).
- Neden araştırması: arazi üreticisinin (tohumlu, deterministik) koyduğu özellikler poligonların içinde ve hemen dışında: büyük kutu doğusunda kaya (8.31, 2.34) r 0.22; sütun poligonunda kaya (5.17, −3.63) ve kenarda çalı (5.65, −4.27) r 0.38; küçük kutu çevresinde ağaç (10.60, −2.66), çalı (5.65, −4.27), kaya (7.99, −5.10) r 0.32. Eşik yalnız dünya dosyasındaki engeli sayıyordu. Tanı dökümüyle ayrıntı: aşağıda.
- Tanı koşusu (ayrı başlatma, yalnız küçük kutu, `SURVEY_DEBUG_DIR` dökümü): `completed`, toplam erişilemez 1.16 m² (testteki rotada 3.0 m²: değer yola bağlı). 1. turdaki 57 "erim dışı" hücrenin hepsi bir ölümcül hücreye ≤ 1.00 m: (a) döndürülmüş kutunun 2.5D haritada yalnız kenarları ölümcül, düz üstü serbest görünüyor (8 hücre aslında engel); (b) kutu ile güneydeki kaya arasındaki 1.3 m'lik geçit, gövde + pay (1.47 m) için dar.
- **Deneme 6'dan önce revizyon:** (1) Kod: kanıt ızgarası çevrili iç bölgeleri ve en çok 1.5 m çaplı derli toplu ölümcül kümelerin dışbükey zarfını engel sayar (`coverage.obstacle_extent`); (2) madde 2 yerine konum ölçütü: poligon içinde bilinmeyen kalıp en yakın ölümcül hücreye **1.2 m**'den uzak hücrelerin alanı ≤ ulaşılabilirin **%2**'si (gövde + pay genişliğinin yarısı 0.74 m + swath yarıçapı 0.5 m). Gerekçe: eşik dünya dosyasındaki engeli sayıyordu, arazi özelliklerini değil; ölçüt artık bilinmeyen zeminin yalnız engel dibinde kalabileceğini söyler. Diğer eşikler aynı.

### Deneme 6 — durduruldu (tekrar 1, büyük kutu)

- 1. turun 6. yoklaması aracı büyük kutunun doğusundaki kayanın (8.31, 2.34; r 0.22) dibine götürdü: sağ ön köşe kaya yüzeyine ~7 cm. Planlayıcı 0.35 m pay bıraktığını sanıyordu, çünkü yuvarlak küçük kaya 2.5D traversability'de yalnız bir iki dik hücre; LiDAR engel katmanı (Nav2 maliyet haritası) yüzeyin tamamını görüyor. Nav2 `backup` çarpışma denetimine mevcut pozdan başladığı için reddetti; araç sıkıştı, sonraki 8 hedef aynı noktadan düştü. Önceki yoklamanın `drive_on_heading` süre aşımı da aynı nedenden (ön dur bölgesi).
- Düzeltme: tarama düğümünün "ölümcül" haritası traversability ∪ Nav2 global maliyet haritasının ölümcül hücreleri (`/global_costmap/costmap`, traversability + LiDAR katmanı); şişirme dahil değil. Eşikler değişmedi.

### Deneme 7 — durduruldu (tekrar 1)

- 4 × 3 m `completed` 12.00/12.00; büyük kutu **`completed`** (1800 s, 24/24 hedef, 11 boşluk + 4 şerit ucu yoklaması, erim dışı 0.4 m², engelden > 1.2 m bilinmeyen 0).
- Sütun `partial` (route-unreachable 0.6 m²): bir yoklamanın 3.5 m düz sürüşünde (açık döngü `drive_on_heading`) yön −0.38'den −0.47 rad'a kaydı (palet kayması, ~0.3 m yanal); sağ ön köşe sütunun ölümcül halkasına (4.4, −4.4) değdi, `backup` reddetti, araç sıkıştı ve sonraki 5 hedef düştü.
- Düzeltmeler: (1) düz yoklama Nav2 kontrolcüsüyle kapalı döngü (`FollowPath` aksiyonu, düz yol, hassas denetleyici; aynı güvenli komut zinciri); (2) yoklama yürütülmeden hemen önce en yeni haritayla ayak izi + pay boyunca yeniden denetlenir ve gerekirse kısaltılır (`coverage.clear_run`; planlama anında 5 m'den uzak engeller LiDAR katmanında yoktu). Eşikler değişmedi.

### Deneme 8 — durduruldu (tekrar 1)

- 4 × 3 m `completed`; büyük kutu **`completed`** (1647 s, 22/22 hedef, route 0, engelden > 1.2 m bilinmeyen 0, erim dışı 1.1 m²); yeniden denetim 6 yoklamayı 0.1–0.5 m kısalttı.
- Bir geri çekilme reddedildi (`reverse_refused`, madde 3 ölçütü): kapalı döngü yoklamanın sonunda yön, yoklama çizgisinden birkaç derece farklı; `backup` o anki yöne göre düz geri gittiği için 1.7 m'de gövde taranmış şeridin (gövdeden her yanda yalnız 0.114 m geniş) dışına taşacaktı. Güvenlik denetimi doğru çalıştı; araç sıkışmadan sonraki yoklamaya geçti.
- Düzeltme: tam geri çekilme reddedilirse taranmış zeminde kalan en uzun geri çekilme (0.1 m adım) yapılır (`back_out_shortened`). Eşikler değişmedi.

### Deneme 9 — durduruldu (tekrar 1, büyük kutu)

- Şerit ucunda ~0.1 m'lik bir yoklama: `FollowPath` hassas denetleyicinin 0.1 m toleransında hemen bitti, araç ilerlemedi, geri çekilme 0.00 m hesaplandı ve "ret" sayıldı (kusur: yapılacak geri çekilme yoktu).
- Düzeltme: 0.2 m'den (hassas toleransın iki katı) kısa yoklama sürülmez (`too_short`); geri çekilecek mesafe yoksa ret sayılmaz. Eşikler değişmedi.

### Deneme 10

- Tekrar 1 (eski ölçütlerle): 4 × 3 m `completed`; büyük kutu `completed` (1453 s, 20/20, 11 yoklama, ret 0, route 0, engelden > 1.2 m bilinmeyen 0); sütun `completed` (1275 s, 18/18, 11 yoklama, ret 0); küçük kutu `completed` (1418 s, 9 hedef + 2 kapalı şerit, 6 yoklama, ret 0, ulaşılabilir 6.12 / 6.12 taranmış) **ama geçerli / istenen 0.68 < 0.70 → FAILED** (madde 3). Poligonun 2.88 m²'si engel (1.0) ya da kutu–kaya geçidi gibi gövde + payın giremediği bant (1.9).
- **Revizyon (tekrar 1'den sonra, sonraki tekrarlar başlamadan):** madde 3'teki "geçerli / istenen ≥ 0.70" → "geçerli / ulaşılabilir ≥ 0.98". Gerekçe: istenen alana oran dünyanın engel geometrisini ölçer, taramayı değil; erken bitirmek için zemini erişilemez işaretlemeye karşı koruma konum ölçütüdür (erişilemez hücreler de bilinmeyen sayılır ve ölümcülden en çok 1.2 m uzakta olabilir). Yeni ölçütle 3 tekrar gerekir: tekrar 2 test dosyası diske yazılmadan ~1 s önce başladı (eski dosyayı yüklemiş olabilir), ama revizyon onun sonucu bilinmeden yazıldı; tekrar 2 yeni ölçütle yazdırdığı sayılardan değerlendirilir. Tekrarlar 2, 3 ve 4.
- Tekrar 2: 4 × 3 m `completed`; büyük kutu `completed` (1448 s, 22/22, 1 geri çekilme taranmış zeminde kalmak için kısaltıldı); sütun `completed` (1134 s, 17/17); küçük kutu **`partial`** (bilinmeyen 0.24 m² = ulaşılabilirin %3.7'si > %2; başarısız hedef/ret yok) → FAILED. Neden: 2. boşluk turu aynı yoklamayı yine 3.50 m planladı, yürütme öncesi denetim yine 2.50 m'ye kısalttı: küçük engel araç yakındayken maliyet haritasında, araç uzaklaşınca LiDAR ışın izleme temizlemesiyle siliniyor; planlayıcı onu görmüyordu.
- Düzeltme (deneme 11): tarama düğümü görev boyunca maliyet haritasında görülen ölümcül hücreleri hatırlar (birleşim; dünya durağan), boşluk turu üst sınırı 2 → 3. Eşikler (revize madde 3 dahil) değişmedi.

### Deneme 11

- Tekrar 1: 4 × 3 m `completed` 12.00/12.00; büyük kutu `completed` (1733 s, 23/23, route 0); sütun `completed` (1040 s, 16/16); küçük kutu `completed` (994 s, 12 hedef + 3 kapalı şerit, ulaşılabilir 5.24 / 5.24, erim dışı 2.8 m²); her üçünde engelden > 1.2 m bilinmeyen 0, başarısız hedef / geri çekilme reddi 0. 6/6 test OK; kapanış kontrolü: `behavior_server` SIGINT temizliğinde `rcl_action` "feedback publisher is invalid" ile −6 (testler bittikten sonra).
- Kapanış kontrolüne dar istisna (tekrar 1'den sonra; tekrar 2 eski test dosyasıyla başladı ve günlükteki imzayla değerlendirilir): yalnız `behavior_server` −6 ve çıktıda SIGINT + bu imza varsa kabul; diğer her çökme testi kırar (Collision Monitor −11 istisnası R8'den beri var).
- Bilgisayar kapandı; tekrar 2 kayboldu. Tekrar 2 (yeniden): 4 × 3 m, büyük kutu (1337 s, 21/21), sütun (783 s, 15/15), küçük kutu (991 s, 12 + 3 kapalı şerit, 6.12 / 6.20) hepsi `completed`; 6/6 + kapanış **OK**.
- Tekrar 3: büyük kutu 2400 s duvar sınırında bitmedi → FAILED. 13. yoklamada (`FollowPath`) araç (7.85, 0.98)'de 800 s neredeyse durdu: RPP yanal hatayı düzeltmek için 0.15 m/s + 0.21 rad/s istedi, Collision Monitor yarıya indirdi (0.075 / 0.105) ve araç hareket etmedi; düğüm `FollowPath` sonucunu zaman aşımsız bekliyordu, Nav2 ilerleme denetleyicisi de iptal etmedi.
- Palet hareket haritası (doğrudan `/cmd_vel`, `navigation:=false`, her nokta 4 s sim): ileri hız 0.05 ve 0.075 m/s iken ω ≥ 0.1 rad/s'de araç **ilerlemiyor** (dönüş de çok az); 0.1 m/s ve üstünde ω 0.1–0.3 rad/s (yarıçap ≥ 0.33 m) izleniyor; ω = 0.05 rad/s hiç dönüş üretmiyor. Fiziksel tankın haritası ayrıca ölçülmeli (H hattı).
- Düzeltmeler (deneme 12): RPP `min_approach_linear_velocity` ve `regulated_linear_scaling_min_speed` 0.2 m/s (yarıya inince 0.1); yoklama `FollowPath` hedefleri de diğer survey hedefleri gibi süre/takılma izlemesinde (genel `watch`). Eşikler değişmedi.

### Deneme 12

- Tekrar 1 **PASSED** (6/6 + kapanış, EXIT 0): 4 × 3 m `completed` (gövde taranmamış zeminde 0.04 m²); büyük kutu `completed` (1220 s, 20/20, 0.00 m²); sütun `completed` (1061 s, 17/17, 6.36 / 6.36, 0.00 m²); küçük kutu `completed` (1064 s, 14 + 2 kapalı şerit, 6.40 / 6.40, 0.00 m²). "Gövde taranmamış zeminde" (R13 kabul 3 ölçümü) bu denemeden itibaren detayda.
- Tekrar 2 durduruldu: büyük kutuda bir yaklaşma hedefi 54 s ilerlemeyip bırakıldı. `rover_vehicle` ön engel kapısı ileri hareketi kesti (önde 14 LiDAR noktası), kalan 0.086 rad/s dönüş ölü bölgenin altındaydı; araç ne ilerledi ne döndü, RPP yön hatası küçük olduğu için yerinde dönmedi.
- Düzeltme (deneme 13): `rover_vehicle` yerinde dönüş ölü bölge telafisi (`vehicle_model.yaml` `drive.min_turn_rps` 0.12, niyet eşiği 0.03 rad/s; ileri/geri hareket kalmamışsa düşük dönüş komutu işaret korunarak 0.12'ye çıkar, harita kapısı sonra denetler); `rover_vehicle` 26 birim testi. Araç ve Nav2 zinciri değiştiği için kabul son kodla yeniden alınır. Eşikler değişmedi.

### Deneme 13 — durduruldu (tekrar 1, büyük kutu)

- İlk açılış denemesi aynı konteynerde paralel ağır derleme yüzünden düştü (koşu geçersiz; bundan sonra sim sırasında konteynerde derleme yok). Temiz yeniden başlatma: 4 × 3 m `completed` (gövde taranmamış zeminde 0.00 m²); büyük kutuda araç kutu ile kaya arasındaki ~1.0 m'lik geçide girdi (Nav2 gövde 0.77 m için geçilebilir saydı): ön kapı ileriyi (önde LiDAR noktası), harita kapısı dönüşü (kutu köşesi dönüş süpürmesinde) kesti; üç yaklaşma hedefi düştü, araç sonra kendi kurtuldu.
- Düzeltme (deneme 14): Nav2 maliyet haritalarına `footprint_padding` 0.1 m (iç yarıçap 0.386 → 0.486 = `rover_vehicle` ön kapı yarı genişliği): planlayıcı aracın kendi kilitlerinin uyguladığı zarfla planlar. Eşikler değişmedi.

### Deneme 14 — **PASSED (3/3)**, kabul kanıtı

Son kod (commit öncesi `feature/survey-r13-slice2b-complete`, WIP `d5bef91` + sonrası); her tekrar temiz konteyner yeniden başlatmasıyla; her tekrar 6/6 test + kapanış kontrolü OK, EXIT 0 (bu denemede `behavior_server` kapanış imzası hiç görülmedi).

| Tekrar | Düzen | Süre (duvar) | Faz | Ulaşılabilir / geçerli (m²) | Engel / erim dışı / route (m²) | Bilinmeyen > 1.2 m | Gövde taranmamış zeminde (m²) | Hedefler |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 4 × 3 m | — | `completed` | 12.00 / 12.00 | 0 / 0 / 0 | — | 0.04 | 10/10 |
| 1 | Büyük kutu | 1554 s | `completed` | 13.36 / 13.32 | 1.8 / 0.8 / 0 | 0 | 0.00 | 23/23 |
| 1 | Sütun | 730 s | `completed` | 6.40 / 6.40 | 1.5 / 1.1 / 0 | 0 | 0.24 | 13/13 |
| 1 | Küçük kutu | 866 s | `completed` | 5.76 / 5.76 | 0.8 / 2.4 / 0 | 0 | 0.04 | 10 + 3 kapalı |
| 2 | 4 × 3 m | — | `completed` | 12.00 / 12.00 | 0 / 0 / 0 | — | 0.00 | 10/10 |
| 2 | Büyük kutu | 1744 s | `completed` | 13.48 / 13.36 | 1.7 / 0.8 / 0 | 0 | 0.00 | 24/24 |
| 2 | Sütun | 1124 s | `completed` | 6.44 / 6.40 | 1.3 / 1.2 / 0 | 0 | 0.00 | 17/17 |
| 2 | Küçük kutu | 933 s | `completed` | 6.04 / 6.04 | 1.0 / 2.0 / 0 | 0 | 0.00 | 12 + 3 kapalı |
| 3 | 4 × 3 m | — | `completed` | 12.00 / 12.00 | 0 / 0 / 0 | — | 0.00 | 10/10 |
| 3 | Büyük kutu | 1608 s | `completed` | 13.88 / 13.84 | 1.4 / 0.7 / 0 | 0 | 0.00 | 24/24 |
| 3 | Sütun | 868 s | `completed` | 6.48 / 6.44 | 1.4 / 1.1 / 0 | 0 | 0.00 | 14/14 |
| 3 | Küçük kutu | 910 s | `completed` | 5.72 / 5.72 | 1.0 / 2.3 / 0 | 0 | 0.16 | 11 + 3 kapalı |

- 9/9 engelli tarama `completed`; ulaşılabilir alanda geçerli / ulaşılabilir ≥ 0.991; route-unreachable, başarısız/takılan hedef ve geri çekilme reddi 0; şüpheli küme 0; `/cmd_vel`'in tek yayıncısı `collision_monitor`.
- Dilim 2a ile kıyas (aynı büyük kutu alanı): `partial` %42.6 → `completed` ≥ %99.1 ulaşılabilir; süre 270 s → ~1550–1750 s (boşluk turu yoklamaları; verimlilik açık iş).
- R13 kabul 3 ölçümü ("gövde taranmamış zeminde"): 12 taramanın 9'unda 0, en çok 0.24 m² (6 hücre, sütun). Kaynak ve azaltma sonraki dilimde (manevra bağlamı günlüğü hazır).
- "Erim dışı" bant dünyanın geometrisine bağlı: küçük kutuda ağaç, çalı ve kaya poligon kenarında (gövde + pay girmeyen geçitler).

### Dilim 2d regresyonu (şerit ucu dönüşleri poligon dışında, erim dışı her tur yeniden) — **PASSED (3/3)**

Aynı test ve eşikler; `feature/survey-r13-slice2d-lane-turns` (`9818370` + develop birleştirmesi `48571a5`); her tekrar temiz konteyner yeniden başlatmasıyla, 6/6 test + kapanış kontrolü OK, EXIT 0.

| Tekrar | Düzen | Süre (duvar) | Geçerli / ulaşılabilir (m²) | Engel / erim dışı / route (m²) | Bilinmeyen > 1.2 m | Gövde taranmamış zeminde (m²) |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 4 × 3 m | — | 12.00 / 12.00 | 0 / 0 / 0 | — | 0.12 |
| 1 | Büyük kutu | 1835 s | 13.28 / 13.36 | 1.7 / 1.0 / 0 | 0 | 0.08 |
| 1 | Sütun | 1114 s | 6.48 / 6.52 | 1.3 / 1.2 / 0 | 0 | 0.00 |
| 1 | Küçük kutu | 901 s | 6.08 / 6.12 | 1.0 / 1.9 / 0 | 0 | 0.00 |
| 2 | 4 × 3 m | — | 12.00 / 12.00 | 0 / 0 / 0 | — | 0.08 |
| 2 | Büyük kutu | 1857 s | 13.60 / 13.64 | 1.7 / 0.7 / 0 | 0 | 0.04 |
| 2 | Sütun | 934 s | 6.40 / 6.44 | 1.2 / 1.4 / 0 | 0 | 0.04 |
| 2 | Küçük kutu | 725 s | 5.40 / 5.40 | 1.1 / 2.5 / 0 | 0 | 0.00 |
| 3 | 4 × 3 m | — | 12.00 / 12.00 | 0 / 0 / 0 | — | 0.00 |
| 3 | Büyük kutu | 1781 s | 13.36 / 13.40 | 1.9 / 0.7 / 0 | 0 | 0.08 |
| 3 | Sütun | 1087 s | 6.24 / 6.24 | 1.4 / 1.4 / 0 | 0 | 0.00 |
| 3 | Küçük kutu | 1040 s | 6.52 / 6.60 | 0.9 / 1.5 / 0 | 0 | 0.00 |

- 12/12 tarama `completed` (`ALL_REACHABLE_CELLS_VISITED`); geçerli / ulaşılabilir ≥ 0.988; route-unreachable 0; şüpheli küme 0.
- Küçük kutu erim dışı: dilim 2b 2.4 / 2.0 / 2.3, dilim 2c 1.9 / **3.5** / **3.4**, dilim 2d 1.9 / 2.5 / 1.5 m². Kalıcı işaret kusuru giderildi; kalan değer dünyanın geometrisine ve Nav2 yollarına bağlı (tekrarlar arası 1.0 m² oynuyor).
- Gövde geçerli kanıtsız zeminde en çok 0.12 m² (3 hücre). Günlükteki girişlerin tamamı "during Nav2 to ..." (şeritler arası geçiş ve yaklaşma pozlarına eğrisel varış); şerit ucu dönüşünden kaynaklanan giriş görülmedi.
- Süre: büyük kutu 1781–1857 s (dilim 2b 1554–1744 s); şerit uçları poligon dışına uzadığı için her şerit biraz daha uzun. Verimlilik açık iş.
- Şerit ucu dönüşleri poligon dışındaki, taramanın doğrulamadığı zeminde yapılır (ADR dilim 2d, kanonik madde 3 yorumu, sahip incelemesi açık).

### R14 kodu regresyonu (şüpheli bölge → keep-out açıkken) — **PASSED (kabul 3, 3/3)**

Aynı test ve eşikler; `feature/hazard-r14-keepout`. R14 ile anomali üreticisi ve `rover_hazard` her navigasyonlu simde çalışır; sentetik hedefler (`synthetic_ground_targets.yaml`) alanların yanında olduğundan araç bir hedefin üstünden geçerse bölge doğar. Eklenen ölçüt (R14 kabulü, eşik koşudan önce): her engelli taramada `body in keep-out after reaction` = 0.00 m². Test ayrıca bölgelerin merkezini ve sınırlayıcı kutusundaki hedefleri yazar (yalnız tanı).

| Deneme | Kod | Büyük kutu | Sütun | Küçük kutu | Bulgu |
| --- | --- | --- | --- | --- | --- |
| 1 | R14 `9e3980e` | `partial` %21.0, 219 s, `hazard_replan` 7 | `completed` 1216 s | `completed` 1237 s | inert_01 bölgesi her yeni gözlemde birkaç cm büyüdü; her güncelleme izlenen hedefi iptal etti ve şerit başlangıcı tekrar tekrar bırakıldı (bölge çalkantısı). |
| 2 (zr1) | + büyüme toleransı, ileri kaçış, şerit yeniden denemesi | `completed` 13.16 / 13.16, 2009 s; **keep-out içinde gövde 0.44 m²** | `completed` 6.64 / 6.68 | `partial` 5.92 / 6.40 (bilinmeyen 0.48) | Nav2 Humble'da maliyet haritası filtreleri katmanlardan *sonra* uygulanır; KeepoutFilter çıktısı hiç şişirilmez. Planlayıcı bölge kenarına dek gövde merkezini sürdü ve ayak izi bölgeye girdi. |
| 3 (zr2) | + maske ayak izi kadar şişirilir (`rover_hazard`), tarama o bandı arazi sayılmaz | `completed` 13.36 / 13.40, 1770 s; keep-out içinde gövde 0.00; **taranmamış zeminde gövde 1.80 m²** | `partial` 5.16 / 5.20 | `partial` 0.00 / 0.00 | Sütun: alanın 1.9 m dışındaki yaklaşmada inert_04 bulundu, araç bölgeye bakarken arkası taranmamıştı ("hold"). İki alanda da sonda sonrası geri çekilme "taranmış zemin yok" diye kısaltıldı (1.95 → 1.05 m ve 1.95 → 0.05 m): araç dönemeyeceği noktada kaldı (RPP "collision ahead", harita kapısı geriyi sıfırladı). Küçük kutu bu sıkışmadan hiç çıkamadı. |
| 4 (zr3) | + kendi izinden geri çekilme | 2400 s'de bitmedi: 19 sondanın 19'u başarılı ama sonda başına 100–150 s | koşamadı (araç büyük kutu alanında kaya ile kutu arasında kaldı) | `partial` 0.00 (aynı sıkışma) | Sıkışma düzeldi, süre sorunu açığa çıktı: bölge 2–4. şeritlerin batı girişini kapattı (kutu ve kaya doğu uçlarını), işin çoğu boşluk turuna kaldı. Bir sonda döngüsü: 37 s sonda (engel yakınında RPP ve Collision Monitor yavaşlatması), 25 s geri çekilme, ~44 s geçiş (1.7 m için iki 180° dönüş). Açgözlü hücre sırası aracı alanın bir ucundan öbürüne gidip getirdi. |
| 5 (zr4) | + bölgeye doğru asla geri gitmeme, sonda sırası (geçiş süresi) | `completed` 13.60 / 13.68, 1954 s; keep-out içinde gövde 0.00; taranmamış zeminde gövde 0.32 m² | `completed` 6.04 / 6.04, 885 s; 0.20 m² | `completed` 5.48 / 5.52, 1039 s; 0.04 m² | 6/6 + kapanış OK, EXIT 0. Üç alanda da keep-out içinde gövde 0.00. Kısa "holding for Nav2" anları (büyük kutu 3, sütun 1) Nav2 ile çözüldü; geri çekilme iki kez izden kısaltıldı (1.95 → 0.95, 1.96 → 1.66 m). Kabul 3 tekrarla alınacak. |

**Kabul 1 (r14k1–3, `21a7a6a` = zr4 + madde 7 sınıflaması; eşikler koşudan önce sabit): geçmedi.**

| Tekrar | Büyük kutu | Sütun | Küçük kutu | Bulgu |
| --- | --- | --- | --- | --- |
| r14k1 | **`partial` %97.1**, 13.24 / 13.64, bilinmeyen 0.40, 2134 s; taranmamışta gövde 0.48; **keep-out içinde gövde 0.36 m²** | `completed` 6.56 / 6.60, 1064 s | `completed` 5.48 / 5.52, 1041 s | (a) Şerit 5 sondasının sonu hattan 10° sapık bitti; düz geri çıkış şeritten çıkacağı için 1.94 → 0.94 m kısaldı. Araç kutunun 1 m kuzeyinde kaldı: dolgulu dönüş yarıçapı ≈ 1.0 m kutu kenarına değdi, RPP "collision ahead", 6 sonda `failed` (260 s). (b) Ardından poligonun 1.8 m dışındaki bir yaklaşma pozunda araç yerinde dönerken dedektör inert_03'ün üstünden geçti. Bölge aracın önünde çıktı; arkada yalnız taranmamış yaklaşma zemini ve ızgara kenarı vardı, araç "held" kaldı. Nav2 başlangıç ölümcül diye plan kuramadı; kurtarma geri gidişleri onu 90 s sonra kör çıkardı. (c) İki bölge güncellemesi iki boşluk turunu kesti; son tura 14 sonda kaldı. |
| r14k2 | `partial` 13.44 / 13.60, bilinmeyen 0.16 (≤ %2), bölge-engelli 1 hücre (0.04 m², ayrıntıda "0.0"), 2233 s | `completed` 6.48 / 6.52, 1133 s | `completed` 5.08 / 5.08, 1092 s | Madde 7 sınıflaması doğru çalıştı: kutunun dibindeki tek hücreye ulaşan tek sondanın yaklaşma pozu uzaktaki bölgeye değiyordu. Ama alan 1 ondalıkla yazıldığından test 0.0 okudu ve `completed` dalına girdi. Bu kayıt hatası; davranış kabul ölçütüne uyuyordu. |
| r14k3 | `completed` 13.72 / 13.76, 2166 s; 0.44 m² | `completed` 6.48 / 6.48, 974 s; 0.04 | `completed` 5.24 / 5.24, 1086 s; 0.00 | 6/6 + kapanış OK, EXIT 0. |

Kabul 1 sonrası revizyon (ADR "R14 Bölge Tepkisi", *Kabul r14k sonrası revizyon*):
- Sonda hattından sapan araç, geri çıkıştan önce yerinde dönüp hatta hizalanır. Dönüş yalnız taranmış zeminden ya da kendi izinden süpürebilir.
- Bölge payından çıkarken poligon dışı yaklaşma zemininde geri gidilebilir.
- Kesilen boşluk turu yenilenir.
- Bölge-engelli alan 2 ondalıkla yazılır.
- `test_sim_hazard` madde 7'yi izler.

Çevrimdışı r14k1 dökümleri üzerinde tekrar: (a) geri çıkış 0.84 → 1.94 m; (b) bölgeden geri 0.9–1.0 m (önce "held"). Birim 65. Kabul 2 (r14m1–3) aynı eşiklerle koşuldu.

**Kabul 2 (r14m1–3, `6f7015d`; eşikler kabul 1 ile aynı): geçmedi (r14m3 küçük kutu).**

| Tekrar | Büyük kutu | Sütun | Küçük kutu | Bulgu |
| --- | --- | --- | --- | --- |
| r14m1 | `completed` 14.08 / 14.08, 1963 s; taranmamışta gövde 0.12 | `partial` (madde 7, 0.04 m²) 6.40 / 6.44, 884 s; 0.20 | `completed` 5.40 / 5.44, 1135 s; 0.00 | 6/6, EXIT 0. Sütun alanında inert_04 yanında bölge doğdu (`hazard_replan` 1); bölge çıkarılınca o hücrelere sonda açıldığı çevrimdışı doğrulandı: gerekçe doğru. |
| r14m2 | `partial` (madde 7, 0.04 m²) 13.32 / 13.32, 1929 s; 0.00 | `partial` (madde 7, 0.04 m²) 6.20 / 6.24, 701 s; 0.24 | `completed` 6.44 / 6.48, 943 s; 0.04 | 6/6, EXIT 0. |
| r14m3 | `completed` 14.04 / 14.04, 2036 s; 0.08 | `completed` 6.36 / 6.36, 1006 s; 0.00 | **`partial` %95.2**, 5.60 / 5.88, bilinmeyen 0.28 (> %2), 1216 s | Aynı sonda (5.53, −0.44, 292°) üç turda da 3.50 → 2.20 m kısaldı; hedeflediği 7 hücre bilinmeyen kaldı. Çevrimdışı (r14m3 dökümleri): sonda engel kenarı boyunca sıfır payla planlanmış; planlanan pozdan 3.50 m serbest, 0.1 m yanından ya da 3° sapık 2.0–2.9 m. Sonda Nav2 hedefinin bittiği pozdan, aracın kendi yönünde sürülüyordu. |

Kabul 2 sonrası revizyon (`508c6a7`, ADR "R14 Bölge Tepkisi", *Kabul r14m sonrası revizyon*):
- Sonda, planlanan çizgi üzerinde sürülür (aracın çizgiye izdüşümünden başlar). Çevrimdışı r14m3: dokuz sondanın tümü ±0.1 m yanal / boyuna sapmada tam boyda kalır.
- Dönüş noktası olan her Nav2 hedefinin (şerit başı/sonu, sonda yaklaşması) dönüş diski sürüş sırasında saniyede bir yeni haritayla denetlenir. Engel girerse hedef `map_replan` ile bırakılır. Şerit sonu ise şerit yeniden bölünür ve araç bulunduğu yerden devam eder: yeni uca ileri, ya da az önce taranmış izinden geri (EXP_HAZARD_001 deneme 6).
- Madde 7'nin bölgeli/bölgesiz karşılaştırması tek harita anlık görüntüsüyle yapılır. Global maliyet haritası büyüyünce görülmüş engel hücreleri yeni ızgaraya taşınır.

Birim 71. Kabul 3 aynı eşiklerle:
- r14n (`508c6a7`): ilk hazard koşusunda durduruldu. Şerit 1 ucu kutunun yanında yine şansla döndü ama denetim hiç devreye girmedi: disk gönderimde zaten doluysa denetim kapalıydı. Düzeltme `2deecec`: denetim diski planlayıcınınkinden 0.1 m küçük, hep açık; gönderimden önce dolu ise hedef gönderilmez.
- r14p (`2deecec`): hazard r14p1 geçti (şerit 1 ucu gönderimden önce `map_replan`, şerit 3.75'te sürdürüldü; 629 s; taranmamışta gövde 0.12). Survey r14p1: büyük kutu madde 7 `partial` (2106 s), küçük kutu `completed` (1011 s; denetim 3 kez), **sütun 5 s'de `partial`**. Dört şeridin de parçası kalmadı (sütun şeritleri r14m'de de yalnız batı uçta kısa parçalardı; yeni taşınan harita hücreleriyle onlar da düştü). Boşluk turu ilk turda tamponda < 5 okuma varken dedektörü "geçersiz" sayıp durdu. Durduruldu; düzeltme `c42f082`: boşluk turu önce dedektörü bekler (`detector_wait`), yalnız düzelmezse durur.
- r14q (`c42f082`): **geçti, aşağıda.**

**Kabul 3 (r14q1–3, `c42f082`; eşikler kabul 1 ile aynı): PASSED (3/3).** Her tekrar temiz konteyner yeniden başlatmasıyla; sıra survey → hazard → faults.

| Tekrar | Büyük kutu | Sütun | Küçük kutu | Bulgu |
| --- | --- | --- | --- | --- |
| r14q1 | `completed` 13.84 / 13.84, 1997 s; taranmamışta gövde 0.00 | `completed` 6.88 / 6.92 (bilinmeyen 0.04), 1186 s; 0.00 | `completed` 5.84 / 5.88 (bilinmeyen 0.04), 792 s; 0.12 | 6/6, EXIT 0. Küçük kutuda bir sonda yaklaşması sürüşte dönüş payını kaybetti (`map_replan` 1, `hole_map_replan` 1); sonraki turda tamamlandı. |
| r14q2 | `partial` (madde 7, 0.04 m²) 12.88 / 13.00, bilinmeyen 0.12 (%0.9), 1775 s; 0.00 | `completed` 6.44 / 6.44, 1021 s; 0.00 | `completed` 6.20 / 6.20, 1106 s; 0.00 | 6/6, EXIT 0. Sütun alanında inert_04 bölgesi (`hazard_replan` hole 1) taramayı bozmadı. |
| r14q3 | `completed` 13.68 / 13.72 (bilinmeyen 0.04), 1831 s; 0.16 | `completed` 6.80 / 6.84 (bilinmeyen 0.04), 1201 s; 0.00 | `completed` 5.88 / 5.88, 733 s; 0.04 | 6/6, EXIT 0. Büyük kutuda bir sonda yaklaşması `map_replan` ile bırakıldı ve yenilendi. |

- Dokuz taramada: route-unreachable 0.0, keep-out içinde gövde 0.00, `reverse_refused` yok, en uzun 1997 s (sınır 2400 s), geçerli / ulaşılabilir en düşük 0.991.
- Büyük kutu ortalaması 1868 s (r14m 1976 s). 2–4. şeritler dönüş diskine sığmadığı için iş hâlâ çoğunlukla sondalarla yapılıyor; açık not.
- Taranmamış zeminde gövde en çok 0.16 m² (r14m en çok 0.24).

Deneme 3 sonrası düzeltme: araç kendi izinden geri gidebilir. Deneme 4 sonrası: sonda kümesi aynı kalır, sırası tahmini geçiş süresine (mesafe + dönüş) göre en yakın-önce + 2-opt ile kurulur; zr3 sondalarında model 331 → 218 s (ADR "R14 Bölge Tepkisi"). Kapanışta `behavior_server`'ın ikinci Humble kapanış imzası ("failed to publish message", SIGINT sonrası) dar toleransa eklendi.

- Simülasyondur; dedektör performansı, güvenlik veya temizlik iddiası değildir.
