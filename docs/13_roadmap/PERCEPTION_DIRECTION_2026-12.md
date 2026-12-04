# Yön: Geometri Yetmiyor — Kamera, Renkli LiDAR ve Görüntü İşleme (2026-12-04)

Durum: Oğuzhan Elmas'ın 2026-12-04 öğle kararları (ADR "2026-12-04 — Algı Yönü, RTK Baz İstasyonu ve Renklendirme Arayüzü"). Envanter ya da ürün seçimi değildir; kamera, model ve kütüphane adları **seçenek**tir, kesin seçim değildir.

## 1. Neden

Gece ve öncesindeki simülasyon çalışması (EXP_TERRAIN_005–019, EXP_VEG_001–002, EXP_NAV_003) şunu gösterdi:

- Yalnız 3B LiDAR + SLAM + Nav2 ile otu taştan, çamuru zeminden ayıramıyoruz. LiDAR ikisini de "yükselti" olarak görüyor. ~10 cm ot geçiliyor, daha uzun ot engel sayılıyor (Oğuzhan: "11 cm'lik çimi engel olarak algılıyor").
- Bazı sorunlar ise sensör eksikliği değil, düzeltilecek karar mantığı. Kamera bunları çözmez.

## 2. Problem listesi ve kim çözer

Hepsi simülasyonda görüldü; gerçek tankta hiçbiri ölçülmedi.

| # | Problem | Kanıt | Kim / nasıl |
|---|---|---|---|
| 1 | Rampaya hedef verilince durup dönüyor, görevi iptal ediyor | Yeniden üretildi (EXP_NAV_004): gölge kuralı aracın yüksekliğine göre değişiyor, planlayıcı iki yol arasında gidip geliyor. Düzeltme gölge hafızası (EXP_NAV_005): 25° 3/3, gerileme yok; `develop`'ta (Oğuzhan onayı) | Rover Core; sonraki adım: kenara yaklaşıp bakarak rampanın üstünden geçmek |
| 2 | Engelin dibinde kilitlenme | EXP_NAV_003: Nav2 kurtarmaları bulunduğu pozu denetliyor; harita kapısı dönüşü ve görülmemiş zemine geri gitmeyi kesiyor | Rover Core |
| 3 | 30° rampada dönerken yalpa kilidi | EXP_TERRAIN_008; sınır 27° | Rover Core + mekanik (kütle merkezi) |
| 4 | Hendek yığını negatif engellere fazla yaklaşıyor | EXP_TERRAIN_019: hendek 4/5, ama negatif parkurda en yakın 0.84 m (kural ≥ 1.0 m) | Rover Core (aday dallarda) |
| 5 | İnişi geç görme | LiDAR ~0.59 m yükseklikte; 20° iniş ancak ~1.6 m'den görünüyor | Mekanik (LiDAR yeri/açısı) + Rover Core |
| 6 | 0.2 m harita hücresi kaba; duvar hücre sınırına düşünce kenar yanlış | EXP_TERRAIN_019 tanısı | Rover Core |
| 7 | Yüksek ot / taş ayrımı | EXP_VEG_001–002 | **Görüntü işleme** (İlker, Baran; Oğuzhan renklendirmeden sonra yardım) + renkli LiDAR (R17) |
| 8 | Zemin türü (çamur, su, gevşek kum) | LiDAR ayıramıyor | **Görüntü işleme** |
| 9 | Özelliksiz yerde konum kayması | Koridorda 7.19 m, çukurda 2.34 m düzeltme | **GNSS RTK** (kendi UM982 baz istasyonu) + mevcut LIO |
| 10 | Gövde altı açıklığı 0.10 m < aşılabilir yükseklik 0.15 m (sim) | Eskiden beri | Mekanik (CAD/ölçüm) |
| 11 | Sim yükü, ara sıra DDS kaybı | EXP_PERF_003 | Rover Core |
| 12 | Sim/gerçek profiller, `sim-v0.4` | Bekliyor | Rover Core |

## 3. Görüntü işleme yönü (seçenekler, kesin değil)

Sözleşme sınırı değişmez: AI/Perception motora komut vermez, zemine "güvenli/temiz/mayınsız" demez. Çıktısı olasılık/kanıt olur ("bu bölge ot olabilir, güven %x"). Haritaya nasıl bağlanacağına ve güvenlik zincirine Rover Core karar verir. Yeni konu/şema ADR ile gelir; ad şimdiden uydurulmaz.

Konuşulan seçenekler:

- **Segment Anything (SAM) ailesi:** görüntüyü parçalara ayırır ama parçanın ne olduğunu bilmez. Büyük model Jetson'da canlı çalışmaya ağır; MobileSAM gibi hafif sürümler var.
  - En büyük kazanç **etiketleme**de olabilir: görüntüyü SAM'e verip parçaladığı bölgelerle etiketlemek, elle etiketlemeyi günlere indirebilir (Oğuzhan).
- **Zemin sınıfı modeli:** açık arazi veri setleri (ör. RELLIS-3D, RUGD, GOOSE) ve/veya kendi veri setimizle eğitilmiş, hafif bir anlamsal bölütleme ya da sınıflandırıcı. Segmentlerden hangisinin ot/toprak/taş olduğunu bu seçer.
- **Hafif modeller (Emir Bey'in notu):** CPU'da çalışabilen YOLO modelleri ve hafif sınıflandırıcılar işe yarayabilir.
- İleri aşama: aracın kendi sürüşünden öğrenen yöntemler (kaynaklar `docs/15_research/VEGETATION_TRAVERSABILITY.md`).

Veri: envanterde kamera yok. Kamera gelene kadar açık veri setleri, yarışma arazisine benzer yerden çekilen videolar ve Gazebo'nun segmentasyon kamerası (yalnız boru hattı testi; gerçek otu temsil etmez) kullanılabilir.

Sahiplik: İlker ve Baran (AI/Perception). Oğuzhan LiDAR renklendirmesini bitirince bu işe, özellikle SAM tarafına yardım eder.

## 4. Konum: GNSS RTK

- Araçta UM982 çift anten (konum + yön), **kendi UM982 baz istasyonumuz** RTK düzeltmesi verir (Oğuzhan, 2026-12-04).
- Onaylı GNSS birleştirme ADR'si (R18) RTK'ya göre uyarlanır. FIX / FLOAT / yok durumları ayrı ele alınır; FIX kaybında LIO + EKF sürer.
- Baz–araç düzeltme bağlantısının (telsiz/ağ) modeli ve protokolü TBD (Nisa, saha ağı).

## 5. LiDAR renklendirme (R17) — sıradaki ana iş

Tasarım: [HEMISPHERE_RGB_COLORIZATION.md](../15_research/HEMISPHERE_RGB_COLORIZATION.md) (ADR 2026-11-28). Oğuzhan'ın 2026-12-04 eklediği sıra ve şartlar:

1. Kameraları birlikte internetten seçmek; önce **kaç kamera ve nasıl yerleşim** konuşulur.
2. Konuşulan yerleşimin aynısını simdeki tankın üstüne koymak.
3. **Kalibrasyon ve görüntüleme arayüzü** (asıl önemli kısım):
   - LiDAR–kamera eşleştirmesi (kamera başına dış kalibrasyon), bütün LiDAR noktalarının doğru kameradan renklenmesi;
   - eşleştirilen bütün kameraları **tek, çok geniş açılı (360° benzeri) sanal kamera** gibi görmek;
   - gerçek tankta da aynı arayüzle çalışılır; mekanik ekip yerleşimi buna göre çizer.
4. Sonra görüntü işleme tarafına (İlker, Baran) yardım.

### 5.1 Kamera yerleşimi konuşması (2026-12-04 öğle, karar değil)

- Oğuzhan'ın düşündüğü düzen (7 birim):
  - LiDAR'ın hemen arkasında hafif öne eğik 4 kamera: aşağı, yukarı, sağ, sol; tam ön hariç;
  - gövde üst yüzeyinin ön köşelerinde sol/sağ 2 kamera: ileriyi, LiDAR'ın kapattığı ön ortayı görür;
  - arkada 1 stereo kamera: arka görüş + derinlik. Gerekçe: arka zaten sürerken haritalanmış oluyor; stereo canlı derinlik ve değişiklik için.
- Sayıyı azaltma seçenekleri:
  - ara düzen (5 birim): 4'lü halka yerine LiDAR arkasında 2 balıkgözü + 2 ön köşe + arka stereo; ön köşeler ileriye stereo derinlik de verebilir;
  - en az düzen (4 birim): 2 balıkgözü + LiDAR üstünde 1 ön kamera + arka stereo.
- Karar yolu: üç düzen sim tankına ayar dosyasıyla takılır. Ölçülenler: renklenebilen LiDAR noktası oranı (ön orta, yakın zemin, yanlar, yukarı), yakın nesnede renk kayması, ön ortada derece başına piksel. Her düzenin 360° sanal görüntüsü gösterilir. Sayıyı Oğuzhan seçer, ürünler ondan sonra birlikte seçilir.
- Açık: halka kameralarının yönü (yukarı/aşağı/sol/sağ ya da çapraz); ön kameranın canlı çalışması; Jetson taşıyıcı kartı ve kamera arayüzü (GMSL2/USB3/Ethernet); bütçe; ön modülün köşe kameralarını kapatıp kapatmadığı (CAD).

### 5.2 İlk geometri karşılaştırması (2026-12-04 öğleden sonra, karar değil)

Gazebo'suz, yalnız geometri: [`scripts/r17_camera_coverage.py`](../../scripts/r17_camera_coverage.py), düzenler [`r17_camera_layouts.yaml`](../15_research/r17_camera_layouts.yaml). Sim LiDAR deseninin (Airy 96 yer tutucusu, öne bakan kubbe) her ışını için bakar:

- hangi kamera o noktayı görüntünün kenarından uzakta görüyor;
- arada gövde, palet, ön modül, LiDAR gövdesi ya da direği var mı.

**Bütün kamera değerleri (yer, açı, mercek, çözünürlük) yer tutucudur. Ürün seçimi değildir.** Her kamera aynı 1920×1200 sensörle hesaplandı; fark yalnız mercekten ve yerleşimden gelir.

| Düzen | Birim (ön + arka) | tümü | ön orta (±20°) | yakın zemin (≤ 4 m) | yanlar | yukarı (≥ 30°) | 1 m'de | ≥ 2 kamera | ön ortada px/° | kamera–LiDAR en uzak |
|---|---|---|---|---|---|---|---|---|---|---|
| A (Oğuzhan, 4'lü halka + 2 köşe + arka stereo) | 6 + 1 | %99 | %100 | %98 | %97 | %99 | %99 | %64 | 15.9 | 0.23 m |
| B (2 balıkgözü + 2 köşe + arka stereo) | 4 + 1 | %90 | %100 | %81 | %98 | %81 | %90 | %68 | 15.9 | 0.23 m |
| C (2 balıkgözü + 1 ön + arka stereo) | 3 + 1 | %90 | %100 | %80 | %98 | %81 | %90 | %63 | 13.3 | 0.11 m |

360° sanal görüntüler: [A](../15_research/r17_coverage/A_7_units.png), [B](../15_research/r17_coverage/B_5_units.png), [C](../15_research/r17_coverage/C_4_units.png).

Ne söylüyor:

- **A neredeyse her yeri renklendiriyor.** Halkanın tam önünü LiDAR gövdesi ve direği kapatıyor; Oğuzhan'ın öngördüğü gibi ön köşe kameraları bu şeridi dolduruyor.
- **B ve C'de iki boşluk var:**
  - aracın hemen önündeki zemin (aşağı −45°'den dik): ot, hendek ve taş için en önemli bölge;
  - tepe (yukarı 65°'ten dik).
  Balıkgözlerini biraz aşağı eğmek zemin boşluğunu küçültür, tepe boşluğunu büyütür. Ayar dosyasında denenebilir.
- Ön ortada derece başına piksel ~13–16. Ot/taş için konuştuğumuz ~15–20 px/°'nin alt sınırında. Daha dar açılı bir ön kamera bunu yükseltir.

Sınırlar:

- LiDAR gövdesi sim işaretçisi boyutunda (yarıçap 3 cm). Gerçek gövde büyükse halkanın ön gölgesi büyür.
- Zemin düz kabul edildi; kalibrasyon hatası ve zaman kayması yok.
- Arka stereo LiDAR'ın görmediği yarıda kalıyor; renklendirmeye girmiyor, ayrı sayılır.

Sıradaki: aynı üç düzeni sim tankına ayar dosyasıyla takmak (R17.1, konu/çerçeve adları için ADR) ve gerçek görüntüyle ölçmek.

## 6. Sıra

1. Rover Core'da açık kalan son işler: rampa afallaması (#1), engel dibinde kilitlenme (#2), hendek yığını kararı (#4).
2. Kamera sayısı/yerleşimi → kamera seçimi → sim kameraları → renklendirici → kalibrasyon + 360° görüntüleme arayüzü.
3. RTK uyarlaması (sim tarafı; donanım geldikçe gerçek).
4. Görüntü işleme tarafına yardım.

## 7. Dış çalışma notu

Emir Bey (ekip kaydı dışında, yol gösteren) bir repo açıp içine bir kurulum koyacağını ve "refactoring kısmı için" Gazebo/RViz tarafımızın oraya gönderilmesini isteyebileceğini söyledi (2026-12-04). Projenin kodunu dış bir repoya göndermek her seferinde Oğuzhan'ın açık onayıyla yapılır; `.env` ve kişisel bilgiler gönderilmez.
