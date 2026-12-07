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

## Sonuç

(henüz yok)
