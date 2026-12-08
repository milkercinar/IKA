# EXP_COLOR_018: Uzakta seyrek renk — ince zemin üçgenlerinde gürültüye dayanıklı düzlük testi

## Deney Başlığı

Sahip 2026-12-08 ~16:30'da canlı gösterimde şunu söyledi: "uzak mesafelerde görüntü nokta nokta oluyor seyrekleşiyor. ayrıca hala boş görünen yerler var ... o boşluklar neden var".

**Kim ve hangi dayanakla:**
- İnsan sahibi: Oğuzhan Elmas. İşi yapan: Oğuzhan Elmas, 2026-12-08.
- Dayanak: "şimdi bu problemleri akşama kadar incele ve 8den önce çözmeye çalış ... temkinli ve inceleye inceleye ilerle".
- Mod: `SIMULATION_ONLY`. Renk görünüştür; hiçbir zemin güvenli/temiz/mayınsız sayılmaz. `/sim/r17/*` yalnız sim gösterim konularıdır; kontrat değişmez.
- Dokunulmayan: `rover_perception/colorizer_node.py`, İlker ve Zeynep'in kodu, güvenlik zinciri, test dünyası.

## Teşhis (keşif, 16:34–16:48; `~/ika_r18_runs/color1208`)

Canlı gösterim (`develop` `ca2f56d`), tur bitti, tank map (0.09, −0.19)'da duruyor.

1. **Ekrandaki "nokta nokta" görüntü çoğunlukla RViz ayarı.**
   - Renkli harita `Points` 3 piksel çiziliyor. RViz kamerasına yakın yerlerde 5 cm'lik vokseller arasında boşluk görünüyor.
   - Veride boşluk yok: görülen bölgelerde 1 m'lik yamaların 5 cm hücre doluluğu medyanı 0.89–0.97 (`map_1640.npy`).
   - Aynı açıdan `Flat Squares` 0.05 m ile çizim kesintisiz (`demo/cmp_a_points.png` → `cmp_b_squares.png`), 31 fps değişmedi.
2. **Büyük boş halka: platonun dik kenarının gölgesi.**
   - Plato 1.5 m yüksek ve kenarları dik. LiDAR ve kameralar aynı yükseklikte (`base_link` + 0.466 m).
   - Kenar dibindeki zemini ikisi de görmüyor. LiDAR haritası (`/mapping/points`) da orada boş.
   - Ağaç ve kaya arkasındaki ışınsal boşluklar da aynı türden gölge. Bunlar renk hatası değil.
3. **Renklenmeyen ama LiDAR'ın gördüğü zemin (asıl düzeltilebilir kısım).**
   - Durgun tek taramada plato zemini 0–5 m'de %96, 5–10 m'de %33, 10–15 m'de %17 renkleniyor (`cap_1700.npz`, `offline.py`).
   - Sebep tarama ağının üçgenleri:
     - Kubbe LiDAR'da öndeki zemin tarama eksenine yakın düşüyor. Sütunlar ~1 cm, halkalar 0.7–2 m aralı; üçgenler çok ince şeritler.
     - LiDAR gürültüsü (σ 1.5 cm) bu şeritlerin normalini rastgele yatırıyor: düz platoda eğim medyanı 35–41°.
     - "Düz" testi (normal ≤ 20°) 5–15 m üçgenlerinin yalnız %34–36'sını geçiriyor. Kalanı uzun kenar sınırına (0.2 + 0.03·r) takılıyor.
     - Ağda delik oluşuyor; kamera tarafında "yüzey yok" çıkıyor, kenarı da aşındırılıyor.
4. **Fiziksel sınır.**
   - LiDAR yerden ~0.59 m yüksekte, halka aralığı ~0.94°. Platoda ~10 m'de halkalar 3 m'den aralı düşüyor.
   - `flat_max_edge` 3 m bilerek bu aralığı köprülemiyor: köprülense aradaki çukurun üstüne düz zemin boyanırdı.
   - Bu sınır gevşetilmez.
5. **Ön deneme (keşif, ön kayıttan önce, yalnız tek tarama \`cap_1700.npz\`):** kenar eğimi testi \`level_tol\` 0.03–0.05 m ile platoda boyanan örnek 0.56 M'den 1.65 M'ye çıktı. 0–10 m LiDAR noktası kapsaması 0.90'dan 0.98'e çıktı. Yüzeyden 0.12 m sapan örnek payı %0.07'den %0.03'e düştü. 10 m ötesi değişmedi (madde 4). Ön kayıtlı ölçütler bu tek taramaya değil, 260 taramalık kayda uygulanır.

## Aday ve ön kayıt (16:48, veri görülmeden önce sabit; sonra değişmez)

**Değişiklik:** `dense.grid_triangles(level_tol=...)` (yeni, varsayılan `None` = eski davranış).
- Verildiğinde düzlük, üçgen normali yerine **her kenarın** eğimiyle sınanır: |Δh| ≤ tan(`flat_deg`) · yatay uzunluk + `level_tol`.
- İnce şeridin 1 cm'lik kenarındaki gürültü `level_tol` ile tolere edilir. Uzun kenarın gerçek eğimi aynı sınırla denetlenir.
- `flat_max_edge` 3 m ve diğer sınırlar değişmez.
- `r17_live_colorize.py --level-tol` varsayılanı 0.05 m (≈ 3 × LiDAR σ).
- Dal `feature/r17-level-tol` (`origin/develop` `0d267ee` üstünde).

**Veri:** EXP_COLOR_017 dokulu kaydı `~/ika_r18_runs/color017/data_tex` (260 tarama, plato rotası).
- Çevrimdışı oynatma: `color017/tools/replay.py` + `evalmap.py` (kopyası `color1208/tools`), `pkg` yolu, canlı ayarlar (`map_max_range` 30, `map_max_range_level` 25, erode 2, ağırlık 0.6 / 1.2 / 4.0), `--every 2`, TF pozu.
- Taban: aynı kod, `level_tol` yok.

**Ölçütler (aday):**
- **L1 kapsama (asıl):** sürülen yolun 8–12 m uzağındaki plato üstü 10 cm hücrelerde (çukur/hendek dışı) renkli hücre payı ≥ taban + 0.05.
- **L2 doğruluk:** EXP_COLOR_017 K1 doku korelasyonu ≥ taban − 0.01.
- **L3 gökyüzü:** K2 gökyüzü payı ≤ %0.01 ve ≤ taban + %0.002.
- **L4 sahte yüzey:** plato üstü, sabit kayaların 1.5 m dışında, plato yüzeyinden 0.12 m'den fazla sapan voksel payı ≤ taban + %0.1.
- **L5 eski kapsama:** K3 (yolun 8 m içi) ≥ taban − 0.005.
- **L6 hız (canlı):** canlı gösterimde tarama başına süre medyanı ≤ 4 s (EXP_COLOR_017 K4 sınırı); harita 3 M sınırına ulaşmaz.
- **L7:** `rover_colorization` birim testleri geçer (yeni test dahil).

Hepsi geçerse `develop`'a alınır. Biri düşerse alınmaz; sonuç yazılır.

**RViz ayarı (ayrı, yalnız gösterim):** renkli harita `Flat Squares` 0.05 m. Repo dışındaki gösterim dosyası (`~/ika_r18_runs/demo/demo.rviz`); deney ölçütü yok.

**Test etkisi:** Renklendirici yalnız `test_sim_colorized_points`'te ve gösterimde çalışır. Navigasyon, harita ve güvenlik zinciri bu kodu kullanmaz; standart regresyon gerekmez. `test_sim_colorized_points` bir kez koşulur.

## Sapma L1 (16:51, çevrimdışı oynatma sürerken, sonuçlar okunmadan)

- Ön kayıtlı L1 ("yolun 8–12 m uzağındaki plato hücreleri") bu rotada tanımsız. Değerlendirme betiğini eski bir harita üzerinde denerken görüldü: hücre sayısı 0. Tank platonun her yerine 8 m'den yakın geçiyor.
- **Yerine L1′:** aynı kaydın ilk 20 saniyesi (tank başlangıçta duruyor, \`replay.py --t1 20\`). Başlangıç noktasının (dünya −24, −4) 5–10 m uzağındaki plato üstü 10 cm hücrelerde (çukur/hendek dışı) renkli hücre payı. Ölçüt aynı: ≥ taban + 0.05.
- Diğer ölçütler (L2–L7) değişmedi; tam kayıtla ölçülür.
- **Bilinen önyargı:** keşifteki tek taramada (\`cap_1700\`, canlı gösterim, başka bir duruş yeri) 0–10 m kapsamasının 0.90'dan 0.98'e çıktığı görülmüştü. L1′ bu bilgiyle seçildi. Sayı yine de ayrı bir kayıttan ve ayrı bir yerden ölçülüyor.
