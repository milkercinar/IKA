# EXP_COLOR_012: IMX219-200 renklendirmesini netleştirme (düzeltilmiş bahçe çekimi + canlı simde ölçüm)

## Deney Başlığı

Oğuzhan Elmas, 2026-12-05 gece: "lidar renklendirmeyi de netleştirip bitir ama bunu için internetten gerçek kameraları ve görüntülerini araştırarak yap".

**Gerçek kamera kontrolü (2026-12-05 gece, `docs/15_research/r17_real_cameras.yaml` `night_check_2026_12_05`):**

- **Örnek görüntü:** satıcıların yayımladığı IMX219-200 örnek çekimi bulunamadı. Seeed veri sayfası ve Waveshare belgelerinde yalnız ürün fotoğrafı var.
- **Yuvarlak görüntü:** üç bağımsız kaynak uyuşuyor:
  - Oğuzhan'ın videosu;
  - Probots ("siyah köşeli daire");
  - 0.87 mm odak uzaklığı ile 3.68 × 2.76 mm sensör hesabı.
- **İzdüşüm modeli açık:** eşit uzaklık mı, eşit katı açı mı? Bu, kamera gelince kalibrasyonla kesinleşir.
- **Stok:** Robotistan'da stokta, 1.948,54 TL (sayfa doğrudan okundu, ~22:00).
- **Jetson Orin NX:** Waveshare belgesine göre destekli; `jetson-io` içinde "Camera IMX219 Dual".
- **Kablo:** düz CSI kablosu ~25 cm için tasarlanmış. Robotistan'da 500 mm 15→22 kablo var (Orin taşıyıcısına uyumu doğrulanmadı). Arducam ağ kablolu uzatma kiti 10 m'ye kadar.

**EXP_COLOR_011 değerlendirme hatası (2026-12-05 gece bulundu):**

- `r17_color_yard.py` render'ları ad + poz ile tekilleştiriyordu, çözünürlüğe bakmıyordu. C2f (C2w pozu, 1220 px) bu yüzden hiç kendi render'ını almadı.
- Değerlendiriciler önceki bir düzenin öneksiz `cam_left`/`cam_right` yüzlerine düştü:
  - başka yaw/eğim;
  - y 0.07, oysa C2f'de 0.10;
  - 1024 px.
- Bu nedenle `yard11` C2f doğruluğu (0.971 / 0.986) yanlış görüntülerle ölçüldü. Aynı hata `yard8`'deki H2n'yi de etkiledi (EXP_COLOR_008).
- Düzeltme `5c2b49e`:
  - çekim her düzeni kendi boyutunda render eder;
  - `r17_evaluate.layout_renders` başka pozdaki render'ı reddeder.
- Sürüş değerlendirmeleri (`rig.yaml` ile) etkilenmedi.

Yalnız simülasyon. Renk görünüştür; hiçbir zemin güvenli/temiz sayılmaz.

## Hipotez A — düzeltilmiş bahçe çekimi (koşudan önce sabitlendi, 2026-12-05 ~21:10; sonra değişmez)

Yeni çekim `yard12`, düzeltilmiş üreticiyle (`f705df2`). C2f ve C2w aynı çekimde değerlendirilir. Ayarlar EXP_COLOR_011 ile aynı: `--step 2 --margin 0 --edge-abs 0.2 --edge-rel 0.03 --flat-deg 20 --flat-max-edge 3.0`.

Kayıt: önceki düşüş değerlendirme hatasıydı; çözünürlük doğruluğu düşürmez.

| # | Ölçüt (C2f) | Eşik |
|---|---|---|
| A1 | Kapsama | ≥ 0.98 |
| A2 | Doğruluk, nokta | ≥ 0.98 **ve** ≥ C2w − 0.01 |
| A3 | Doğruluk, yoğun | ≥ nokta − 0.02 |
| A4 | Yoğun / boyanan | ≥ 5× |

**Karar:**

- A1–A4 geçerse EXP_COLOR_011'deki "açık bulgu" kapanır.
- Biri düşerse bulgu açık kalır ve nedeni yeniden aranır.

## Bölüm B — canlı renklendirme

Canlı ölçüm tam simde yapılacak: Gazebo + LiDAR + 2 × IMX219-200 + `r17_live_colorize.py`, sürüş deseniyle; ölçüm `r17_live_probe.py` ile.

Önce bir pilot koşulur (sayılmaz). Eşikler pilottan sonra, sayılan koşudan önce bu dosyaya eklenir.

## Hipotez C — 200° merceğin iç kalibrasyonu (koşudan önce sabitlendi, 2026-12-05 ~21:40; sonra değişmez)

Kamera gelince ilk iş iç kalibrasyon olacak. Aracın, izdüşüm modeli bilinmeyen bir 200° merceği doğru öğrendiği bilinmeli. Bu deney kamera gelmeden önce bunu sınar.

**Araçlar:**

- Kamera modeline Kannala-Brandt (KB4) eklendi (`280a836`).
- `r17_intrinsic_calib.py`: OpenCV balıkgözü kalibrasyonu, aykırı görüntü eleme, daire ölçümü.
- `r17_intrinsic_sim.py`: dama tahtasını bilinen bir mercekten ışın izleyerek görüntüler.
  - Kenar yumuşatma 3×3, bulanıklık 0.6 px, gürültü σ 2.
  - Asal nokta merkezden (+3.7, −2.1) px kaydırılmış.

**Koşu:** iki doğru mercek; IMX219 2×2 birleştirilmiş kip 1640 × 1232, f = 388.4 px, daire 200°.

- **Eşit katı açı** (`--truth equisolid`): daire görüntüye sığar.
- **Eşit uzaklık** (`--truth equidistant`): daire üstten/alttan kesilir.
- Her biri 30 görüntü, tohum 1.
- 9 × 6 iç köşe, 5 cm kare; 0.3–0.8 m mesafe; tahta merkezi eksenden en çok 85°.

**Ölçütler (her iki mercek için):**

| # | Ölçüt | Eşik |
|---|---|---|
| C1 | RMS | ≤ 0.5 px |
| C2 | Odak uzaklığı hatası | ≤ %0.5 |
| C3 | Açı hatası, eksenden 80°'ye kadar | ≤ 0.1° |
| C4 | Açı hatası, 90°'ye kadar | ≤ 0.3° |
| C5 | Ölçülen daire | 200° ± 2° ("aralık dışı" = düştü) |

**Yalnız yazılanlar:** 100°'ye kadar açı hatası (tahtaların ötesi); asal nokta hatası; atılan aykırı görüntüler.

**Karar:**

- C1–C5 geçerse araç gerçek kamera için hazır sayılır (simde).
- Biri düşerse çekim yönergesi ya da model (örn. double sphere) yeniden düşünülür.

**Duman testi (sayılmaz, 8 görüntü):** RMS 0.27 px (1 aykırı atıldıktan sonra), f 388.5. Daire "aralık dışı" çıktı: merkeze yakın tahtalarla polinom büyük açıda dönüyor. Çekimde dış halka şart.

## Ortam

- Experiment ID: EXP_COLOR_012
- Tarih: 2026-12-05/06
- Araştırmacı: Oğuzhan Elmas; insan sahibi Oğuzhan Elmas
- Dal: `feature/r17-live-c2` (`IKA-wt-roll`). Zincir `~/ika_r18_runs/night/chain68.sh`, çıktı `~/ika_r18_runs/color012/`.
- Fiziksel donanım: yok.

## Sonuç

### Bölüm A — GEÇTİ (zincir `chain70`, 2026-12-05 21:45, `5a53f42`)

`yard12`: 110 render, eksik yok. Her düzen kendi yüzlerini aldı: C2f 1220 px, C2w 612 px.

| Ölçüt | C2f | C2w (karşılaştırma) | Eşik | Durum |
|---|---|---|---|---|
| A1 Kapsama | 0.9967 | 0.9961 | ≥ 0.98 | GEÇTİ |
| A2 Doğruluk, nokta | **0.9917** | 0.9940 | ≥ 0.98 ve ≥ 0.984 | GEÇTİ |
| A3 Doğruluk, yoğun | 0.9927 | 0.9932 | ≥ 0.9717 | GEÇTİ |
| A4 Yoğun / boyanan | **17.4×** | 4.4× | ≥ 5× | GEÇTİ |

- EXP_COLOR_011'deki "açık bulgu" kapandı. `yard11`'de C2f 0.971 / 0.986 çıkmıştı, çünkü başka bir düzenin görüntüleriyle ölçülmüştü. Doğru görüntülerle doğruluk C2w ile aynı düzeyde.
- Süre (bu masaüstü, tek tarama): nokta 0.13 s, yoğun 0.89 s.
- Hold-out medyanı 0.003 m.

### Bölüm C — GEÇTİ (zincir `chain70`, 2026-12-05 21:49–21:51)

Her mercekte 30 görüntü üretildi. 28'i kullanıldı; 2 aykırı görüntü otomatik atıldı.

| Ölçüt | Eşit katı açı | Eşit uzaklık | Eşik | Durum |
|---|---|---|---|---|
| C1 RMS | 0.18 px | 0.16 px | ≤ 0.5 | GEÇTİ |
| C2 Odak hatası | 388.68 / 388.4 = %0.07 | 388.72 = %0.08 | ≤ %0.5 | GEÇTİ |
| C3 Açı hatası ≤ 80° | 0.070° | 0.036° | ≤ 0.1° | GEÇTİ |
| C4 Açı hatası ≤ 90° | 0.110° | 0.054° | ≤ 0.3° | GEÇTİ |
| C5 Daire | 199.6° | 199.3° | 200 ± 2° | GEÇTİ |

Yalnız yazılanlar:

- Açı hatası 100°'ye kadar: 0.12° / 0.18°.
- Asal nokta hatası: 0.41 / 0.28 px.
- KB katsayıları: eşit katı açıda k1 = −0.0426 (kuramsal −1/24 = −0.0417); eşit uzaklıkta k ≈ 0.

**Yorum:**

- Araç, mercek iki modelden hangisi olursa olsun 200° merceği öğreniyor. Gerçek kamerada k1'in değeri hangi model olduğunu da söyleyecek (≈ −0.04 eşit katı açı, ≈ 0 eşit uzaklık).
- Çekim yönergesi: 30 görüntü, dış halka dahil.
- 1640 × 1232 kipinde ölçüldü. 3264 × 2464'te piksel hataları iki katına çıkar, açı hataları aynı kalır.

### Bölüm B — pilot (sayılmaz)

`pilot_live_C2f_rough`: pürüzlü alan, görülmemiş başlangıç (137, 150), sürüş deseni.

- **Kapsama (1.5–15 m LiDAR noktası, 0.10 m içinde renkli nokta):** medyan 0.951, en kötü 0.936.
- **Dilimler (≥ 200 nokta):** en kötü medyan 0.939. Arka iki dilimde LiDAR noktası yok (kubbe öne bakıyor).
- **Diğer:** yoğun / LiDAR 31×; hız 0.63 tarama / sim s; gerçek zaman oranı 0.70; tarama süresi 1.3–1.5 s; harita 675 bin voksel.
- **Sorun:** renkli taramalar 90 s yerine yalnız ilk 46 s'yi kapsıyor. Renklendirici hata vermeden durdu. Atlama nedeni (görüntü yaşı?) kaydedilmiyordu.
  - Sayaç eklendi: "no new scan" / "images older than --max-dt" ve kamera başına görüntü yaşı. Sayılan koşudan önce ikinci pilot koşulacak.

#### Pilot 2 (sayılmaz; zincir `chain72`, 2026-12-05 22:06–22:09)

Pilot 1 ile aynı koşul, yeni sayaçlarla.

- Sonuç pilot 1'in neredeyse aynısı:
  - 29 renkli tarama, yine 16.9–62.9 sim s arası; saat 107.3 s'ye kadar ilerledi.
  - Kapsama medyanı 0.949, en kötü 0.934; dilimlerin en kötü medyanı 0.937; yoğun / LiDAR 31×; gerçek zaman oranı 0.69.
- **Neden bulundu:**
  - 62.9 s'den sonra her adımda "images older than --max-dt". Görüntü yaşı tarama anında bütün kameralarda **0.4 s**, sınır `--max-dt 0.4`.
  - Renklendirici her saniye *en yeni* taramayı *en yeni* görüntüyle eşliyordu. Görüntüler 0.5 s'de bir geliyor, çizim gecikmesi var; ikisinin evresi sabit 0.4 s farka kilitlendi ve her tarama atıldı.
  - Öncesinde de taramaların yarısı aynı nedenle atlanıyordu: yaş 0.4–1.0 s.
- **Düzeltme:**
  - Renklendirici son 3 s'lik taramaları tutuyor ve görüntü zamanına en yakın boyanmamış taramayı seçiyor (`--scan-buffer 3`).
  - Ölçüm aracı, boyanan eski taramayı eşleyebilsin diye 6 s'lik tarama tutuyor.
  - Renklendirme testleri 26/26.
- Sayılan koşudan önce pilot 3 koşulacak.

#### Pilot 3 (sayılmaz; zincir `chain74`, 2026-12-05 22:25–22:29, `6f37095`)

Pilot 2'nin düzeltmesiyle aynı koşul.

- **Düzeltme çalıştı:**
  - 69 renkli tarama, 13.5–101.5 sim s; saat 103.9 s'ye kadar ilerledi. Pencerenin tamamı kaplandı.
  - Yalnız 1 eşleşmeyen tarama.
  - Hız 0.77 tarama / sim s; gerçek zaman oranı 0.69.
- **Kapsama:** medyan 0.950, p10 0.943, **en kötü 0.465**. Dilimlerin en kötü medyanı 0.912; yoğun / LiDAR 36×.
- **Kötü taramalar (27.5, 87.0, 94.0 s):**
  - Sağ dilimler (6–7) 0–0.3, kapsama 0.47–0.77.
  - Neden: kamera görüntüleri renklendiriciye ayrı ayrı ulaşıyor. Bir kamera bir sonraki kareye geçmişken öbürü eskisinde kalıyor. Seçilen tarama bir kameraya 0.5 s uzak kalıyor ve o kamera dışarıda kalıyor.
- **Düzeltme:**
  - Kamera başına son 3 kare tutuluyor.
  - Tarama, en uzak kamerası zamanca en yakın olacak biçimde seçiliyor.
  - Her kamera taramaya kendi en yakın karesini veriyor.
- Pilot 4 koşulacak; sayılan koşu ondan sonra.

#### Pilot 4 (sayılmaz; zincir `chain76`, 2026-12-05 22:48–22:52, `8eccdca`)

- 83 renkli tarama, pencerenin tamamı (88.3 s); hız 0.93 tarama / sim s.
- Kapsama medyanı 0.950, p10 0.947, **en kötü 0.935**; 0.80 altı tarama yok.
- Dilimlerin en kötü medyanı 0.923; yoğun / LiDAR 36×.
- 4 eşleşmeyen tarama; gerçek zaman oranı 0.70.
- Yan kaybı düzeldi.

## Hipotez B — canlı renklendirme, sayılan koşular (koşudan önce sabitlendi, 2026-12-05 ~22:55; sonra değişmez)

**Kurulum:**

- Kod: `feature/r17-live-c2` `8eccdca` (pilot 4 ile aynı).
- Düzen: C2f (2 × IMX219-200, 3264 × 2464). Rig `--scale 1.0 --rate 2`.
- `r17_live_eval.sh ... 90`: 90 sim s ölçüm, sürüş deseni `r17_drive_cmd.py`.
- Dünya `rough_terrain`, 4 görülmemiş başlangıç, her biri bir kez (zincir `chain77`):
  - pürüzlü alan `x:=137 y:=150`;
  - kayalık `x:=-40 y:=40`;
  - merdiven `x:=15 y:=-35`;
  - hendek `x:=137 y:=44`.
- Ölçüm: `r17_live_probe.py`. 1.5–15 m arası LiDAR noktası, 0.10 m içinde renkli nokta varsa "kaplanmış"; dilimler ≥ 200 nokta.

**Ölçütler (her koşu ayrı ayrı):**

| # | Ölçüt | Eşik |
|---|---|---|
| B1 | Renkli taramaların kapsadığı süre | ≥ 81 s (pencerenin %90'ı) |
| B2 | Kapsama medyanı | ≥ 0.93 |
| B3 | Kapsama p10 | ≥ 0.90 |
| B4 | Kapsaması 0.80'in altında kalan taramaların payı | ≤ 0.05 |
| B5 | Dilim medyanlarının en küçüğü | ≥ 0.88 |
| B6 | Yoğun / LiDAR noktası (medyan) | ≥ 10× |
| B7 | Renkli tarama hızı | ≥ 0.5 / sim s |

**Karar:**

- 4 koşunun hepsi B1–B7'yi geçerse B geçer. Anlamı: C2f ile canlı renklendirme simde sürüş sırasında kesintisiz çalışıyor (bu masaüstünde; Jetson'da ölçülmedi).
- Bir koşu düşerse arazisi ve nedeni sınır olarak yazılır, B geçmez.
- Renk görünüştür; hiçbir zemin güvenli/temiz sayılmaz.

### Bölüm B — DÜŞTÜ (zincir `chain77`, 2026-12-05 23:02–23:14, `a2b4c8a` = kod `8eccdca`)

| Koşu | B1 süre | B2 medyan | B3 p10 | B4 < 0.80 payı | B5 dilim min | B6 yoğun | B7 hız | Durum |
|---|---|---|---|---|---|---|---|---|
| pürüzlü (137, 150) | 86.0 s | 0.944 | 0.941 | 0.000 | 0.922 | 36.5× | 0.92 | GEÇTİ |
| kayalık (−40, 40) | 88.8 s | 0.954 | 0.950 | **0.064** | 0.926 | 36.3× | 0.87 | **DÜŞTÜ (B4)** |
| merdiven (15, −35) | 86.5 s | 0.966 | 0.961 | 0.014 | 0.944 | 34.0× | 0.82 | GEÇTİ |
| hendek (137, 44) | 86.7 s | 1.000 | 0.969 | 0.015 | 0.998 | 134.8× | 0.74 | GEÇTİ |

**Karar (ön kayda göre):** B geçmedi. Kayalık koşuda taramaların %6.4'ü 0.80'in altında; eşik ≤ %5.

**Neden:**

- Kötü taramaların hepsi eksik yüz setiyle işlenmiş:
  - kayalık 78.5 s: "8/10 cameras", sol dilim 0.28;
  - kayalık 88.0 s: kapsama 0.0, yalnız 99 bin nokta. Yalnız yukarı bakan yüzler kalmış.
  - merdiven 61.9 s ve hendek 78.6 s: sağ yan 0.
- Her kameranın 5 yüzü (sanal küp yüzleri) ayrı konularda geliyor. Renklendirici bazı yüzlerin o ana ait karesi henüz gelmeden taramayı işliyor; o yüzler `--max-dt` dışında kalıp atılıyor.
- Ortalama kapsama yüksek (0.944–1.000), sorun ara sıra oluşan eksik setlerde.

**Düzeltme ve tekrar:**

- Bir yüzün o ana ait karesi henüz gelmemişse renklendirici bekliyor; tarama tampondan düşmek üzereyse eksik setle işliyor.
- Tekrar ayrı bir deney olarak koşulacak (EXP_COLOR_013), yeni ön kayıtla.
