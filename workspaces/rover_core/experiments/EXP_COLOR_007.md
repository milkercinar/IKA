# EXP_COLOR_007: R17 yoğun renklendirme (tarama ağı) ve satın alınabilir gerçek kameralar

## Deney Başlığı

Oğuzhan Elmas, 2026-12-05 ~11:10, canlı gösterimden sonra: "lidar renklendirme pek hoşuma gitmedi ... yoğunluklu bir renklendirme olmamış. İnternetten gerçekten alabileceğimiz kameraları araştır, bu kameraların özelliklerine göre bir renklendirme yap."

Sorun: LiDAR noktası boyamak (her LiDAR noktasına bir piksel rengi) rengi LiDAR yoğunluğunda bırakır. Airy benzetimi 900 × 96 ışın, yaklaşık 0.4° × 0.95°. 1920 piksellik bir kamera yaklaşık 0.06°/piksel. Yani kamera 15–25 kat daha sıktır ve bu bilginin çoğu atılıyordu.

Yöntem (`rover_colorization/dense.py`):

- Tarama halka × sütun ızgarası olarak üçgenlenir (`grid_triangles`). Bir üçgen ancak en uzun kenarı `edge_abs + edge_rel · menzil` sınırının altındaysa, ya da düz (yukarıya 20° içinde) ve kenarı ≤ 3 m ise kalır. Böylece nesne kenarları arasına sahte yüzey gerilmez.
- Ağ her kameraya derinlik testiyle çizilir (`render_range`). Her STEP × STEP piksel, kendi rengiyle 3B noktaya geri izdüşürülür (`dense_points_grid`).
- Renk görünüştür. Hiçbir zemin güvenli/temiz/mayınsız sayılmaz; araç komutu yoktur.

Kameralar: **değişiklik (2026-12-05 ~12:20, hiçbir sayılan koşu yapılmadan önce).**

İlk liste (ZED X One GS, ISX031 GMSL2) Oğuzhan tarafından reddedildi: "saçma sapan alamayacağımız kameralar bulma ... tanesi maximum 5 bin TL ... türkiyeden alabileceğim ... setupıma bağlayabileceğim". O düzenlerle (R1–R3) hiçbir değerlendirme koşusu yapılmadı. R1 sürüş kaydı yarıda kesildi ve kullanılmayacak.

Yeni düzenler yalnız `r17_real_cameras.yaml` → `budget_tr` ürünlerinden kuruldu (`r17_camera_layouts.yaml`):

- **Waveshare IMX219-160 (CSI).** SAMM'da stokta (30 adet), 1.630,90 TL KDV dahil, erişim 2026-12-05.
  - Satıcı sayfaları yalnız 160° köşegen veriyor. Yatay/dikey açı 1640 × 1232 kipinde eş-uzaklık modeliyle türetildi: 128° × 96°.
  - Gerçek kalibrasyonla değişecek.
- **T1_imx219_2_side:** 2 × IMX219-160, sol + sağ (yaw ±90°), 15° aşağı.
- **T2_imx219_2_front:** 2 × IMX219-160, ±55°, 15° aşağı.
- **T3_imx219_2_usb1:** T1 + önde USB Waveshare IMX335 (A) (92.6° yatay, 1920 × 1080). USB kamera stoğa girerse kullanılır.

Orin NX taşıyıcılarında genelde 2 CSI girişi var (taşıyıcı modeli henüz kayıtlı değil). Üçüncü kamera bu yüzden USB'den bağlanır. Arka stereo kamera sahipte mevcut (model kayıtlı değil). Renklendirmeye girmiyor.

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

- `color007/drive_{T1_imx219_2_side,T2_imx219_2_front,T3_imx219_2_usb1}`: gerçek görüntü boyutu (`--scale 1.0 --face-px 1024 --rate 2`), aynı sürüş deseni, her düzen bir kez.
- `color007/yard7`: yeni bahçe çekimi, T1/T2/T3.

Sabit ayarlar:

- `--step 3` (IMX219 1640 px / 128° ile piksel aralığı yaklaşık 0.23°; keşifteki yarım boy adım 2'ye denk);
- `--edge-abs 0.2 --edge-rel 0.03 --flat-deg 20 --flat-max-edge 3.0`;
- sürüşte `--every 5 --max-dt 0.3`.

Hesap belirlenimli. Her düzen ve veri bir kez değerlendirilir.

Ölçütler, her düzende ayrı ayrı (T1, T2, T3):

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
  - `r17_dense_eval.py drive ~/ika_r18_runs/color007/drive_<L> OUT.json --step 3 --every 5 --max-dt 0.3 --edge-abs 0.2 --edge-rel 0.03 --flat-deg 20 --flat-max-edge 3.0`;
  - `r17_dense_eval.py yard ~/ika_r18_runs/color007/yard7 OUT.json --layouts T1_imx219_2_side,T2_imx219_2_front,T3_imx219_2_usb1 --step 3 (aynı ağ ayarları)`.
- Fiziksel donanım: yok.

## Sonuç

### Koşu (2026-12-05 12:30–12:45)

Kod commit'i `e18c5dc` (eval_commit.txt). Değerlendirilen kod ön kayıttan beri değişmedi; yalnız düzen ve kamera katalog eklemeleri oldu. Veri: `~/ika_r18_runs/color007/` (zincir `chain50`).

| Ölçüt | Eşik | T1 (2 yan) | T2 (2 ön-çapraz) | T3 (2 yan + USB ön) |
|---|---|---|---|---|
| 1 Zemin yoğunluğu, 2–8 m (yoğun / nokta) | ≥ 5× | 164.9 / 33.1 = **4.99× düştü** | 228.5 / 69.5 = **3.29× düştü** | 549.3 / 76.8 = 7.15× |
| 2 Hold-out medyanı / > 0.2 m payı | ≤ 0.05 m / ≤ %5 | 0.016 m / %2.6 | 0.017 m / %2.3 | 0.017 m / %2.9 |
| 3 Gök sızıntısı (medyan) | ≤ 0.01 | 0.007 | 0.003 | 0.004 |
| 4 Bahçe doğruluğu, yoğun ≥ nokta − 2 | | %99.59 ≥ %99.16 | %99.70 ≥ %99.56 | %99.69 ≥ %99.46 |
| 5 Bahçe yoğun / boyanan nokta | ≥ 5× | 6.45× | **4.26× düştü** | 6.74× |
| 6 Süre medyanı (masaüstü) | ≤ 1.5 s | 0.45 s | 0.52 s | 0.80 s |
| **Karar** | | **düştü** (1) | **düştü** (1, 5) | **geçti** |

Yalnız yazılan: kapsama, yani boyanan LiDAR noktası / bütün LiDAR noktaları (kendi gövde dahil, kaba).

| Düzen | Bahçe | Sürüş |
|---|---|---|
| T1 | ~%34 | ~%37 |
| T2 | ~%82 | ~%82 |
| T3 | ~%73 | ~%71 |

### Yorum

- Yoğun renk yöntemi IMX219 ile de çalışıyor:
  - geometri hatası 1.6–1.7 cm;
  - renk doğruluğu nokta boyamadan yüksek;
  - süre bütçenin içinde.
- Yoğunluk farkı sensörden geliyor. IMX219-160 piksel aralığı yaklaşık 0.08°, LiDAR'ınki 0.4° × 0.95°. Adım 3'te yoğun / nokta oranı yaklaşık 4–7×; T1 eşiğin hemen altında (4.99).
- **Asıl eksik kapsama.** 2–3 IMX219-160 kamera LiDAR yarım küresinin %37–82'sini görüyor. Oğuzhan'ın hedefi "bütün yarımküre lidarı renklendir". Bu yüzden T1–T3'ün hiçbiri sipariş önerisi değil.
- Sonraki adım: kapsama aramasıyla (`r17_coverage_search.py`) tam yarım küre için gereken kamera sayısı ve açıları bulunur. Ayrı ön kayıtlı deney: EXP_COLOR_008.
