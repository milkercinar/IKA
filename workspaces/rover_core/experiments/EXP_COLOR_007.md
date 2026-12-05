# EXP_COLOR_007: R17 yoğun renklendirme (tarama ağı) ve satın alınabilir gerçek kameralar

## Deney Başlığı

Oğuzhan Elmas, 2026-12-05 ~11:10, canlı gösterimden sonra: "lidar renklendirme pek hoşuma gitmedi ... yoğunluklu bir renklendirme olmamış. İnternetten gerçekten alabileceğimiz kameraları araştır, bu kameraların özelliklerine göre bir renklendirme yap."

Sorun: LiDAR noktası boyamak (her LiDAR noktasına bir piksel rengi) rengi LiDAR yoğunluğunda bırakır. Airy benzetimi 900 × 96 ışın, yaklaşık 0.4° × 0.95°. 1920 piksellik bir kamera yaklaşık 0.06°/piksel. Yani kamera 15–25 kat daha sıktır ve bu bilginin çoğu atılıyordu.

Yöntem (`rover_colorization/dense.py`):

- Tarama halka × sütun ızgarası olarak üçgenlenir (`grid_triangles`). Bir üçgen ancak en uzun kenarı `edge_abs + edge_rel · menzil` sınırının altındaysa, ya da düz (yukarıya 20° içinde) ve kenarı ≤ 3 m ise kalır. Böylece nesne kenarları arasına sahte yüzey gerilmez.
- Ağ her kameraya derinlik testiyle çizilir (`render_range`). Her STEP × STEP piksel, kendi rengiyle 3B noktaya geri izdüşürülür (`dense_points_grid`).
- Renk görünüştür. Hiçbir zemin güvenli/temiz/mayınsız sayılmaz; araç komutu yoktur.

Gerçek kameralar (`docs/15_research/r17_real_cameras.yaml`, kaynaklı, 2026-12-05) ve düzenler (`r17_camera_layouts.yaml`):

- **R1_zedgs_4:** 4 × Stereolabs ZED X One GS Wide (AR0234, 1920 × 1200, 110° × 80°, global shutter, GMSL2).
- **R2_isx031_fish_2:** 2 × Waveshare ISX031 H190 balıkgözü (1920 × 1536, 197° × 162.3°), sol ve sağ.
- **R3_mixed_4:** iki balıkgözü + ön ve arka ZED.

Kanıtladığı yalnız simülasyondur (`SIMULATION_ONLY`). Gerçek kamera, gerçek kalibrasyon ve Orin NX süresi kanıtı değildir.

## Keşif (eşiksiz, yöntemi şekillendirdi; ölçüt sayılmaz)

1. **Sürüş `drive2_A_7_units`** (yarım boy görüntü, adım 2).
   - Doğrudan derinlik tamamlama (en küçük filtre) yatık zeminde sapıyordu: hold-out p90 0.41 m. Bu yüzden ağ yöntemine geçildi.
   - Halka ağı ile:
     - nokta başına 56.7 bin → 469 bin;
     - 2–8 m zemin yoğunluğu 56.5 → 684 nokta/m²;
     - gök sızıntısı 0.0001;
     - hold-out medyanı 1.8 cm, p90 5.9 cm, %2.2'si > 0.2 m;
     - tarama başına 0.78 s.
2. **Bahçe `yard3`** (A/B/C, adım 2): yoğun renk doğruluğu nokta boyamaya göre düşmedi.

   | Düzen | Nokta boyama | Yoğun | Oran | Yoğun süre |
   |---|---|---|---|---|
   | A | %99.13 | %99.49 | 32× | 2.06 s |
   | B | %99.12 | %99.36 | 23× | 1.30 s |
   | C | %99.47 | %99.69 | 15× | 0.90 s |

   Hold-out medyanı 0.3–0.4 cm.

## Hipotez (koşudan önce sabitlendi, 2026-12-05; sonra değişmez)

Veri, yöntemin hiç görmediği veridir:

- `color007/drive_{R1_zedgs_4,R2_isx031_fish_2,R3_mixed_4}`: gerçek görüntü boyutu (`--scale 1.0 --face-px 1024 --rate 2`), aynı sürüş deseni, her düzen bir kez.
- `color007/yard7`: yeni bahçe çekimi, R1/R2/R3.

Sabit ayarlar:

- `--step 4` (tam boy görüntü; keşifteki yarım boy adım 2'ye denk);
- `--edge-abs 0.2 --edge-rel 0.03 --flat-deg 20 --flat-max-edge 3.0`;
- sürüşte `--every 5 --max-dt 0.3`.

Hesap belirlenimli. Her düzen ve veri bir kez değerlendirilir.

Ölçütler, her düzende ayrı ayrı (R1, R2, R3):

1. **Yoğunluk (sürüş):** 2–8 m zemin yoğunluğu, yoğun ≥ 5 × nokta boyama.
2. **Geometri (sürüş, hold-out: çift halkalarla ağ, tek halkalarla karşılaştırma):**
   - medyan ≤ 0.05 m;
   - > 0.2 m payı ≤ %5.
3. **Gök sızıntısı (sürüş):** yoğun noktalarda mavi-baskın renk payı ≤ 0.01.
4. **Renk doğruluğu (bahçe):** yoğun doğruluk ≥ nokta boyama doğruluğu − 2 puan.
5. **Yoğunluk (bahçe):** yoğun nokta sayısı ≥ 5 × boyanan LiDAR noktası.
6. **Süre (sürüş, bu masaüstü işlemci):** tarama başına yoğun süre medyanı ≤ 1.5 s.

Yalnız yazılanlar, eşik yok:

- yukarıdan harita görüntüleri;
- hold-out kapsaması;
- nokta boyama süresi;
- düzenler arası karşılaştırma.

Karar kuralı:

- **Bir düzende 1–6 hepsi geçerse** o düzen için yoğun renk "simülasyonda doğrulandı" sayılır.
  - Canlı düğümde yoğun kip varsayılan olur (`--dense`).
  - Kamera önerisi geçen düzenler arasından yapılır.
- **Biri düşerse** o düzen için benimsenmez; sonuç kaydedilir.
- **Süre ölçütü** masaüstü işlemcidir. Orin NX'te GPU'ya taşıma ayrı bir iş olarak kalır.

## Ortam

- Experiment ID: EXP_COLOR_007
- Tarih/saat: 2026-12-05
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Git commit / branch: `feature/r17-dense-color` (ön kayıt commit'i bu dosyanın ilk commit'i)
- Komutlar:
  - `r17_dense_eval.py drive ~/ika_r18_runs/color007/drive_<L> OUT.json --step 4 --every 5 --max-dt 0.3 --edge-abs 0.2 --edge-rel 0.03 --flat-deg 20 --flat-max-edge 3.0`;
  - `r17_dense_eval.py yard ~/ika_r18_runs/color007/yard7 OUT.json --layouts R1_zedgs_4,R2_isx031_fish_2,R3_mixed_4 --step 4 (aynı ağ ayarları)`.
- Fiziksel donanım: yok.

## Sonuç

(koşudan sonra doldurulacak)
