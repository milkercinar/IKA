# EXP_COLOR_017: Renkli harita kalitesi (dokulu dünya, yüzey örnekleme, ağırlıklı birleştirme)

## Deney Başlığı

2026-12-07 14:20 canlı gösterimde sahip renkli haritayı kabul etmedi:
"Lidar renklendirme ve haritalama şu an rezalet durumda. Beyaz boşluklar var, ayrıca renklendirme dokusu çok kötü ve anlamsız duruyor ... Hem düzgün renklendirmiyor, hem seyrek".

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-07.
- Dayanak: "Benden onay bekleme, git ve düzelt ... Kameraların konumunda ya da modelinde değişiklik yapabilirsin lazımsa, yaparsan bana bildir."
- Mod: `SIMULATION_ONLY`. Renk görünüştür; hiçbir zemin güvenli/temiz/mayınsız sayılmaz. `/sim/r17/*` yalnız sim gösterim konularıdır; kontrat değişmez.

## Teşhis (koşulardan önce, keşif; 15:40)

Plato başlangıcı, 20 s duruş ve üç Nav2 hedefinden oluşan bir sürüş kaydedildi (`~/ika_r18_runs/color017`, rosbag). Renklendirici çevrimdışı oynatıldı ve görüntüler yazılımla çizildi.

1. **Kalibrasyon doğru.**
   - LiDAR noktaları gerçek ağaç küreleriyle mm düzeyinde örtüşüyor (radyal artık medyanı ≤ 1 cm).
   - Kamera yüzlerine izdüşüm ağaçlara tam oturuyor.
   - Arada "kameralar ters" gibi görünen bir sonuç çıktı. Bu, çevrimdışı aracımdaki bir hataydı (görüntü dosyaları alfabetik sıralanmıştı) ve düzeltildi. Canlı düğümü etkilemiyor.
2. **Dünya dokusuz ve parlak.**
   - Her yüzey tek renk; güneş parlaması kamerayla birlikte kayıyor.
   - Haritada yol boyunca açık renkli yay biçimli lekeler oluşuyor.
   - Tankın kendi gölgesi yakın zemine koyu lekeler bırakıyor.
   - Renkten okunacak bir doku yok: "anlamsız doku".
3. **Canlı harita voksel sınırına dolmuş.** Günlükte `map 1500000 voxels` (sınır 1.5 M). Sınırdan sonra uzak bölgeler siliniyor: boşluklar.
4. **Piksel başına nokta.**
   - Yakında yoğun, uzak zeminde çizgili.
   - Sığ açıyla bakılan uzak zeminde bir piksel adımı desimetreler kaplıyor.
   - Tarama başına 730 bin nokta, sınırı hızla dolduruyor.
5. **Ağaç kenarlarında gökyüzü rengi.** Silüet pikselleri arkadaki gökyüzünü alıyor.

## Değişiklikler (tek paket hâlinde; her biri ayrıca çevrimdışı karşılaştırıldı)

1. **Dünya (yalnız görünüş), `rough_terrain_v0.11`.**
   - Her yüzeye mat (`roughness` 1, `specular` 0), prosedürel ve döşenebilir doku verildi (`sim_textures.py`): toprak, plato, rampa, çamur, çakıl, çim, kaya, kabuk, yaprak, beton.
   - Zemin ve 1.5 m'den büyük kutular aynı geometride, metre ölçekli doku koordinatlı mesh görseli aldı.
   - Çarpışma ve LiDAR geometrisi aynı kaldı. Aynı noktadan alınan tarama farkı, LiDAR gürültüsüyle aynı: medyan 1.45 cm (eski–eski 1.42 cm). Kayıp ya da yeni dönüş yok.
2. **Renklendirici `--mode surface`** (`dense.surface_points`).
   - Tarama ağı 3B'de `--spacing` 0.04 m ile eşit örneklenir.
   - Her örnek, onu görüntü merkezine en yakın gören kameradan boyanır (ağa göre görünürlük).
   - Silüet ve derinlik sıçramasının `--erode` 1 hücre yakını o kamerayla boyanmaz.
3. **Haritaya ekleme menzili `--map-max-range` 15 m.** Ağırlıklı ortalama `dense.view_weight`:
   - 1.5 m altı 0.05;
   - 3–8 m arası 1;
   - ötesi (8/r)².
4. **`--map-cap` 3 M.**

## Hipotez ve ölçütler (dokulu kayıt koşulmadan önce sabit, 2026-12-07 15:40; sonra değişmez)

**Veri ve karşılaştırma:**
- Dokulu dünyada aynı rota (plato başlangıcı, 20 s duruş, hedefler map (3, −9), (12.5, 0), (6, −1)), tek kayıt.
- Taban: önceki varsayılan (`pixels`, düz ortalama, menzil sınırı yok).
- Yeni: `surface`, varsayılan parametreler.
- İkisi de aynı kayıtla, ~1 Hz tarama, TF haritası.

**Ölçütler (yeni yöntem):**
- **K1 doğruluk/hizalama.**
  - Plato üstü vokseller seçilir: üst yüzeyin ±5 cm içi, çukur/hendek kenarından ≥ 0.5 m uzak.
  - Bunların parlaklığı ile aynı (x, y)'deki gerçek doku (albedo) parlaklığı arasındaki korelasyon ölçülür.
  - Ölçüt: yeni ≥ taban + 0.05.
- **K2 gökyüzü kenarı.** Gökyüzü renkli voksel payı (B > 200 ve B − R > 15): yeni ≤ %0.1 ve yeni ≤ taban.
- **K3 kapsama.** Plato üstünde, sürülen yolun 8 m içindeki 10 cm hücreler (çukur/hendek dışı); renkli voksel içeren pay ≥ 0.95.
- **K4 hız.** Canlı düğümde tarama başına işlem süresi medyanı ≤ 4 s ve koşu boyunca harita sınırına ulaşılmaz.
- **K5.** `rover_colorization` ve `rover_simulation` birim testleri geçer.

**Bilgi (eşik değil):**
- plato dışı alçak zeminin kapsama payı;
- voksel sayısı;
- RViz ekran görüntüleri (sahibin gördüğüyle karşılaştırma için).

Koşu sırası, sonuç ve sapmalar aşağıya eklenecek.

## Sonuç (2026-12-07 16:50)

**Ön kayıtlı karşılaştırma (dokulu kayıt `data_tex`, 260 tarama, aynı rota):**

| Ölçüt | Taban (`pixels`) | Yeni (ön kayıttaki varsayılanlar) | Durum |
|---|---|---|---|
| K1 doku korelasyonu | 0.763 | 0.757 | **GEÇMEDİ** (gereken ≥ 0.813) |
| K2 gökyüzü payı | %0.17 | %0.002 | geçti |
| K3 kapsama | 0.994 | 0.989 | geçti |
| K5 birim testleri | | 37 + 16 | geçti |

K1'in ön kayıtlı biçimi düştü. Aşağıdaki değişiklikler bu düşüşten **sonra**, keşif olarak yapıldı. Ön kayıtlı sonuç değişmez; yeni değerler bilgi amaçlıdır ve bağımsız bir sayılan koşuyla doğrulanmadı.

**Sapmalar (keşif, K1 düştükten sonra):**
1. Ağırlık `view_weight` yakın 0.6 / tam 1.2 / uzak 4.0 m (ön kayıtta 1.5 / 3 / 8): en yakın görüş kazanır. K1 0.757 → 0.780.
2. `--erode` 2 (ön kayıtta 1): ağaç kenarlarında kalan gökyüzü sızıntısı kalktı. K1 → 0.796, gökyüzü %0.003, K3 0.972.
3. Menzil: nesneler 30 m, düz zemin (`--map-max-range-level`) 25 m (ön kayıtta tek sınır 15 m). 15 m'de ağaçlar ve alt zemin haritaya hiç girmiyordu. Son değerler: K1 0.796, gökyüzü %0.001, K3 0.972, 2.23 M voksel.
4. Konumu yer gerçeğiyle değiştirince K1 0.79 kaldı: sınır konum değil, görüntü ve voksel çözünürlüğü.
5. Çevrimdışı araçta görüntü dosyaları alfabetik sıralanıyordu ("110.000.png" "18.500.png"den önce). Bu, bir süre "kameralar ters" diye yanlış bir teşhise yol açtı. Sayısal sıralamayla düzeltildi; canlı düğümü etkilemez.

**K4 canlı (16:05–16:15, dokulu plato, başsız Gazebo, aynı rota, son varsayılanlar):**
- Tarama başına süre medyanı 3.64 s (en çok 4.39 s, 7 günlük satırı) ≤ 4 s: **geçti**.
- Harita en çok 1.05 M voksel, sınır 3 M: **geçti**.
- Bir kez, renklendirici geride kalınca tampondan düşmek üzere olan tarama 3/10 yüzle boyandı (tasarım gereği; renk hatası değil).
- RViz görüntüleri: `~/ika_r18_runs/color017/live/{still,g1,g2,g3,end}.png`. Beyaz kenar yok, zemin dokulu. Boyanmayan koyu alanlar plato kenarının arkası ve çukur tabanı, yani LiDAR'ın görmediği yerler.

**Canlıdan sonra doku düzeltmesi (yalnız görünüş):** Haritada zemin "bulutlu" görünüyordu. Dokunun 1–5 cm'lik çakılları 5 cm'lik voksellerde ortalamaya karışıyor, geriye yalnız büyük lekeler kalıyordu. Zemin dokularına 4–12 cm taşlar (koyu, orta, açık) ve 6–14 cm kuru ot öbekleri eklendi; büyük ölçekli leke genliği azaltıldı. Geometri yine aynı.

**Canlı koşu 2–3 (16:18–16:30, yeni doku):**
- Zemin harita ölçeğinde çakıllı toprak gibi görünüyor (`live2/`, `live3/`).
- Ama uzak ağaç tepelerinde gökyüzü renginde hilaller var.
- İlk düzeltme denemesi: TF yokken hareket düzeltmesiz boyamayı kaldırmak. Tek turda 17 bekleme oldu, ama hilaller kaldı.

**Kök neden (keşif, 16:33–16:58; `liverec/`):**
- Renklendirici çalışırken alınan kayıtta canlı harita gökyüzü payı **%0.53** (7733 voksel). Aynı kaydın çevrimdışı oynatması **%0.003**.
- Kamera başına izdüşüm denetimi (`tools/skyhit.py`): ağaç tepesi noktalarının gökyüzüne düşme payı dönüş hızından ve 0.8 s'ye kadar eşleşme farkından bağımsız. Hareket düzeltmesi doğru çalışıyor.
- Canlı haritada uzak ağaçlar çevrimdışına göre 0.5–1 m daha geniş yayılmış. Gökyüzü vokselleri bu taşan kısımlarda.
- Sebep: renklendiricinin tek iş parçacığı bir adımda 2–4 s meşgul. Bu sürede `/tf` (~43 mesaj/s) 100 mesajlık kuyruğu taşırıyor. Arabellekteki boşluklar boyunca bakışlar ara değer alıyor; dönüşte yanlış poz çıkıyor. Ağaçlar bulaşıyor, silüet kenarlarının gökyüzü pikselleri yeşil komşusuz tek başına kalıyor. Kayıtta TF eksiksiz olduğu için çevrimdışı görünmüyordu.
- Düzeltme: TF dinleyicisi kendi düğümünde ve iş parçacığında, kuyruk derinliği 2000 (`r17_live_colorize.py`). Canlı doğrulama `live4/` (sonuç aşağıda).

**Live4 (17:00) geçersiz:** Bir önceki ölçüm koşusunu elle durdururken 11 ROS süreci öksüz kaldı (`twist_mux`, `rover_vehicle_node`, IMU adaptörü vb.). Nav2 üç hedefte de "Controller patience exceeded" ile vazgeçti, tank hiç kımıldamadı. Harita 144 bin vokselde kaldı (gökyüzü 0, ama sürüş yok). Öksüzler öldürüldü; zincir artık her koşudan önce kalan ROS/Gazebo süreçlerini temizliyor. Doğrulama `live5/` ile tekrarlanıyor.

**Live5 (17:10, TF düzeltmesiyle, yayın hızlandırmasından önce):**
- Canlı harita gökyüzü payı **%0.0024** (1.44 M vokselde 35; önceki %0.53).
- Üç hedef tamam. Adım medyanı 4.02 s (6 günlük satırı).
- RViz `live5/end.png`: ağaçlarda hilal yok.

**K6 — regresyon (ön kayıt, 2026-12-07 17:25, veri yok):**
- Dokulu dünya bütün arazi testlerinin dünyası olduğu için, `develop`'a almadan önce `integration/loc-color` dalında EXP_LOC_001 ile aynı liste ve eşiklerle koşulur. Eşikler:
  - çukur ×5: 5/5, çukur ≥ 0.92 m, hendek ≥ 0.81 m, düşme 0, iz örneği 0;
  - eğim ×5 ≥ 4/5;
  - dağ ×5 ≥ 4/5;
  - tarama ×3 ≥ 2/3;
  - konum ×3 3/3;
  - diğer tekli testler geçer (`test_sim_colorized_points` dahil).
- EXP_LOC_001 adayı J1/J2'de düşerse aynı liste yalnız renk dalında koşulur.
- Live6 (TF düzeltmesi + yayın hızlandırması) K4 hızını yeniden ölçer.

**Live6 (17:15, son kod: TF iş parçacığı + `array.array` yayını):**
- **K4 hız (yeniden): adım medyanı 2.72 s** (en çok 4.10 s, 11 günlük satırı; önce 3.64–4.02 s). Harita 1.84 M voksel, sınır 3 M: geçti.
- Gökyüzü payı %0.0034 (62 voksel). Eksik setle boyama 0. TF beklemesi 0. Üç hedef tamam.
- RViz `live6/{still,g1,g2,g3,end}.png`.
- Mesaja çevirme 1.1 M nokta için 1.03 s'den 0.04 s'ye indi (rclpy `bytes` atamasını bayt bayt denetliyor).

**Not (başka sahip):** `rover_perception/scripts/colorizer_node.py` da `out.data = bytes` ile yayımlıyor; büyük bulutlarda aynı yavaşlık olabilir. Bu kod Oğuzhan Elmas'ın dokunma kapsamında değil; perception sahibine öneri olarak iletilmeli.

## Sapma K6 (regresyonun geri kalanı alınmadan önce, 2026-12-07 18:25)

- K6 yalnız renk dalında (`IKA-wt-r12` `bc16c71`, `loc001/reg`) 17:40'ta başladı. Çukur koşuları 1–4 geçti (beşinci sürüyor).
- Liste 30 koşu, yaklaşık 5–6 saat. Titreme adayı EXP_LOC_002 de aynı liste ile ayrıca sınanırsa toplam 10–12 saat olur; sahip ikisinin de bugün bitmesini istedi.
- **Değişiklik:**
  - Renk dalı dizisi beşinci çukur koşusundan sonra durdurulur.
  - Araya EXP_LOC_002 duruş ölçümü alınır (`loc002/chain8.sh`).
  - J1–J3 geçerse listenin **tamamı** (çukur ×5 dahil) `develop` + bu renk dalı + EXP_LOC_002 adayı birleşimi üzerinde koşulur. Bu dizi iki değişikliğin K6'sı sayılır.
  - J1–J3 düşerse renk dalı listenin kalanıyla tamamlanır: çukur ×5 zaten var, diğerleri aynı sayılarla.
  - Birleşik dizide bir eşik düşerse iki değişiklik ayrı ayrı yeniden koşulur (EXP_LOC_001 sapma 3 kuralı).
- Liste ve eşikler değişmedi. Renk dalının çukur ×5 sonucu ayrı bilgi olarak yazılır.

## K6 sonucu, renk dalı tek başına (2026-12-07 18:30): **GEÇMEDİ** — dokulu test dünyası alınmadı

`loc001/reg/test_sim_terrain_negative` ×5 (`bc16c71`, dokulu `rough_terrain.sdf`). Testlerin hepsi geçti, düşme 0, iz örneği 0. Ancak ön kayıtlı mesafe eşikleri:

| Koşu | Çukur (≥ 0.92 m) | Hendek (≥ 0.81 m) |
|---|---|---|
| 1 | 1.01 | 1.06 |
| 2 | 1.02 | 1.01 |
| 3 | 1.28 | 1.01 |
| 4 | **0.90** | 1.09 |
| 5 | 1.04 | **0.75** |

- Hendekte 0.75 m, `develop` serilerindeki en düşük değerin (yaklaşık 40 koşuda 0.83 m) altında.
- Dokulu dünyada çarpışma ve görsel geometri aynı (birim testleri). Fark görsel ağlar ve kaplamalardır: GPU yükü, LiDAR'ın ışınladığı ağ yüzeyi. Sebep gösterilmedi; tek seri dağılım da olabilir.
- Ön kayıt gereği bu hâli `develop`'a alınmaz.

**Yeni aday (`feature/r17-color-quality`, koşudan önce, 18:35):**
- Dokular ayrı bir dünyaya taşındı: `rough_terrain_textured.sdf` (`generate_rough_terrain.py --textured`, modeller `tex_` ön ekli).
- Test dünyası `rough_terrain.sdf` ve bütün modelleri `develop` ile bayt bayt aynı; yalnız manifestteki `revision` satırı değişti. Renk gösterimi dokulu dünyayı kullanır.
- Bu adayda testlerin gördüğü değişiklik yalnız renklendirici betikleridir (`r17_live_colorize.py`, `dense.py`). Bunlar yalnız `test_sim_colorized_points`'te ve gösterimde çalışır.
- K6 aynı liste ve eşiklerle, EXP_LOC_002 J1–J3 geçerse birleşik dalda, geçmezse yalnız bu dalda yeniden koşulur ("Sapma K6" kuralı). Eşikler değişmedi.

## K6 birleşik dizi (`integration/loc2-color` `0126818`, 18:40–20:00): **GEÇMEDİ**, durduruldu

`~/ika_r18_runs/loc002/reg`:
- Çukur ×5: 5/5. En düşük çukur 0.97 m, en düşük hendek 0.95 m; düşme 0, iz örneği 0 (eşikler geçti).
- **Eğim ×5: 3/5 (eşik ≥ 4/5).**
  - Koşu 1: bilinen aralıklı hata, 30° yaklaşma 4.81 m > 4.5 m. Geçmişte 7 kez; bu sabah `e563adf`'de de görüldü.
  - Koşu 5: yeni hata. 15° tepede konum 0.4–0.7 m saptı, tank inemedi ("mapped obstacle in the turning sweep").
  - Koşu 5'in aynısı yüzlerce `develop` eğim koşusunda hiç görülmedi. Büyük olasılıkla EXP_LOC_002 tutmasından (dururken yayımlanan düzeltme iç değerden 0.5 m'ye kadar farklı kalabiliyor); orada incelenir.
- Kural gereği iki değişiklik ayrı ayrı yeniden koşulur. Dizi 20:01'de durduruldu.

**Renk dalı tek başına (`0e3495c`; derlenen `b7ddc16` yalnız kayıt farkı), aynı liste ve eşikler, `~/ika_r18_runs/color017/reg_alone` (`chain12.sh`), 20:02'de başladı.**
- Bu dalda testlerin gördüğü dünya `develop` ile bayt bayt aynı.

## K6 renk dalı tek başına (`b7ddc16`): **GEÇMEDİ** (2026-12-07 20:24, çukur koşusu 4)

`~/ika_r18_runs/color017/reg_alone`:

| Koşu | Çukur (≥ 0.92 m) | Hendek (≥ 0.81 m) | İz örneği | Sonuç |
|---|---|---|---|---|
| 1 | 1.20 | 1.04 | 0 | geçti |
| 2 | 1.04 | 0.98 | 0 | geçti |
| 3 | 0.96 | 0.83 | 0 | geçti |
| 4 | **0.89** | 1.08 | **çukur 32** | **düştü** |

- Koşu 4: `d_in_pit` ayağında (hedef çukurun içinde) araç kenarda durdu; `base_link` çukura 0.89 m. Testin dikdörtgen izi kenara 32 örnek değdi. Düşme yok.
- **Testlerin gördüğü kod ve dünya `develop` ile aynı:**
  - kurulu `rough_terrain.sdf`'nin md5'i `develop` üretimiyle aynı;
  - `rover_bringup` ve gezinme paketlerinde fark yok;
  - renklendirici bu testte çalışmıyor.
- Yani bu sonuç büyük olasılıkla `develop`'un kendi seyrek sınır durumu. Ön kayıt gereği yine de renk dalı `develop`'a alınmaz.
- Dizi sürüyor; kalan koşular `develop` tabanı olarak EXP_NAV_019'a veri sayılır (20:30 ön kaydı).
- **Gösterim:** renk düzeltmesi `IKA-wt-r12` ile kullanılabilir (`~/ika_r18_runs/demo/start_demo.sh`). `develop`'a alınması sahibin kararına bırakıldı.

**Dizinin tamamı (21:57):**

| Test | Sonuç | Eşik |
|---|---|---|
| çukur ×5 | **4/5** (koşu 4 iz 32) | 5/5 |
| eğim ×5 | 4/5 (koşu 2: 30° etek hedefi `status 6`) | ≥ 4/5 |
| dağ ×5 | 4/5 (koşu 1: zirve `status 6`) | ≥ 4/5 |
| tarama ×3 | 3/3 | ≥ 2/3 |
| konum ×3 | 3/3 | 3/3 |
| tarama-konum, eşleme, gezinme, pürüz, kaygan, duman, renkli noktalar | geçti | geçer |
| hendek şeridi | **düştü** (`a_lane_end` `status 6`, araç (7.76, 0.44)) | geçer |

**K6 sonucu: GEÇMEDİ** (çukur 4/5, hendek şeridi). Renk dalı `develop`'a alınmadı.
- İki düşüş de `develop`'un kendi sonuçlarıyla aynı:
  - hendek şeridi `develop`'ta sürekli düşüyor (geçmişte 30 koşunun 23'ü; `nav011` `dev_ditch`);
  - çukurdaki iz değmesi EXP_NAV_019'da inceleniyor.
- Ön kayıtlı listede hendek şeridinin "geçer" yazılması bir hataydı: `develop` da geçemiyor.
- **Sahip kararı:** renk dalının testlerde çalışan kodu `develop` ile aynı. Sahip kabul ederse `develop`'a alınabilir (sabah raporunda sade dille).

**Son canlı kontrol (21:58–22:02, `b7ddc16` kodu, dokulu gösterim dünyası `rough_terrain_textured.sdf`):** `~/ika_r18_runs/color017/live_final/{still,g1,g2,g3,end}.png`.
- Üç hedef SUCCEEDED. Adım 2.18–3.45 s; harita 1.87 M voksel; eksik setle boyama 0.
- Görüntülerde:
  - zemin dokusu sürekli;
  - ağaç tepeleri yeşil, gövdeler kahverengi; gökyüzü bulaşması görülmedi;
  - koyu alanlar LiDAR'ın görmediği yerler (plato kenarı gölgesi). Renkler yalnız görünüştür; hiçbir zemini güvenli göstermez.

## Sahip kararı (2026-12-08 ~05:30): `develop`'a alındı

**Karar:** Oğuzhan, gece özetinden sonra "tamam, onaylıyorum. devam et" dedi. Önerilen "renk dalını `develop`'a al" kararını onayladı. K6 ön kaydının "alınmaz" sonucu bu sahip kararıyla aşıldı; K6 sonucu kayıtta olduğu gibi kalır.

**Gösterim kontrolü (`demo/colour-loc3` `b25ba13`, 2026-12-08 01:30–01:35):**
- `develop` titreme düzeltmesi + bu dal birlikte;
- üç hedef SUCCEEDED;
- ekran görüntüleri `~/ika_r18_runs/color017/live_demo/`.

**Birleştirme (`origin/develop` `285e66e` bu dala, çakışmasız):**
- Kod (`ros2_ws`, `config`, `scripts`) `b25ba13` ile birebir aynı; farklar yalnız kayıt dosyalarında.
- Birim testleri: `test_rough_terrain` + `rover_colorization` + `test_lio_map_bridge` 72/72.

**Değişmeyenler:**
- Kamera konumu ve modeli değişmedi (C2q).
- Testler dokusuz `rough_terrain.sdf` ile koşar; dokular yalnız gösterim dünyası `rough_terrain_textured.sdf`'tedir.
