# Zorlu Arazi Otonomisi: Eğim, Merdiven, Çukur ve Uçurum

Durum: Canonical gereksinim ve tasarım (2026-11-24, ADR "R16 Zorlu Arazi Kapsamı"). Uygulama MVP R16'da dilim dilim yapılır. Bu belgedeki sayıların hepsi **simülasyon yer tutucusudur**; gerçek araç ölçümü değildir.

Güncel (2026-12-04, ADR "2026-12-04 — Gece", Proposed):

- Simde tırmanış sınırı 27°'de kaldı. 30° tırmanış simde çalışıyor ama benimsenmedi: yön bilmeyen harita ile 28° yalpa durdurması rampada çelişiyor, çukura yaklaşma da arttı (EXP_TERRAIN_008).
- Dar hendek köprüsü (`bridge_max_gap_m`, `bridge_landing_m`) kodda, varsayılan kapalı (EXP_TERRAIN_009, EXP_TERRAIN_013). Hendek + çukur için aday yığın (yaklaşıp bakma, yalnız görülmüş zeminden yaklaşma, köprü belleği, duvar yüzü hücresi) aday dallarda: EXP_TERRAIN_014–019.
- Duvarlı hendek şeridi dünya v0.10'da.

İlgili: [AREA_SURVEY_AND_HAZARD_ROUTING.md](AREA_SURVEY_AND_HAZARD_ROUTING.md) (mayın-farkında tarama kuralları), [ROUGH_TERRAIN_TEST_WORLD.md](../08_simulation_gazebo/ROUGH_TERRAIN_TEST_WORLD.md) (test dünyası), [MINE_AWARE_AREA_SURVEY.md](../00_overview/MINE_AWARE_AREA_SURVEY.md).

## 1. Neden

Sahip kararı (Oğuzhan, 2026-11-24):

- "Gerçek arazide bir eğime girip çıkması isteniyor, dağlık taşlık bir arazi."
- "Merdiven isteyen yarışmalar da var ve tankımız çıkabilecek."
- "önünde bir çukur var, ya da uçurum bunu tespit edip düşebileceğini bilip oraya gitmemeli ... merdiven çıkıyorsa merdiven boşluğuna düşmemeli."

2026-11-24'teki durum (ölçülerek bulundu):

- Gazebo zemini fiziksel olarak düzdü. `terrain_v0.2` kabartısı yalnız görseldi (−3/+6 cm). Tek gerçek eğim küçük bir rampaydı.
- Planlayıcı görülmemiş hücreden rota çizebiliyordu (`allow_unknown: true`).
- `rover_vehicle` harita kapısı görülmemiş zemine yalnız **geri** gitmeyi durduruyordu; ileri gitmeyi durdurmuyordu.
- Uçurum kenarının ötesi LiDAR'da "bilinmiyor" (−1) kalıyor ve engel sayılmıyordu.
- Devrilme bekçisi yoktu (IMU roll/pitch izlenmiyordu).
- `max_slope_deg` 20 ve engel bandı ≥ 0.15 m elle yazılmış yer tutuculardı. Bu bantla merdiven basamağı duvar sayılır.

Güncel eğim durumu (2026-12-03, ADR "Eğim 25°, Yakın Alan Zemin Ayırma, Hedefe Israr", EXP_TERRAIN_005, EXP_NAV_002):

- Geçilmez eğim 27°: sahibin 25° tırmanma tasarım değeri + 2° pay. Tankta ölçülmedi.
- 18–27° geçilebilir ama en pahalı; planlayıcı bu zemini yalnız daha yumuşak yol yoksa kullanır.
- Yakın alan 2B dilimi tırmanılabilir rampa yüzünü artık duvar saymaz (ray ground filter). Zeminden 0.10 m'den yüksekte duran her şey yine engeldir.
- Ulaşılamayan operatör hedefinde araç en yakın ulaşılabilir noktaya gider, yeniden dener, sonra gerekçeli kodla (`GOAL_NOT_TRAVERSABLE` vb.) biter (RT-2).
- Simde 25° platform 3/3 tırmanıldı, 30° platform 3/3 reddedildi.

## 2. Gereksinimler

Her madde Gazebo'da sınanabilir olmalı. Fiziksel kabul ayrı kapıdır (H hattı).

| ID | Gereksinim | Kabul ölçüsü (simülasyon) |
| --- | --- | --- |
| RT-1 | Araç, sınırı içindeki eğime otonom girer, tırmanır, iner ve eğimden çıkar. | Eğim parkurunda hedef `SUCCEEDED`; yuvarlanma/takılma yok; en büyük roll/pitch kayıtlı. |
| RT-2 | Sınırı aşan eğim (yokuş ya da yan eğim) engel sayılır; araç dolaşır ya da açıkça "erişilemez" der. | Gerçek eğimi sınır üstündeki bölgeye gövde girmez. |
| RT-3 | Çukur, hendek, uçurum kenarı ve merdiven boşluğu (negatif engeller) tespit edilir; araç içine girmez, düşmez. | Her tehlikenin gerçek poligonuna gövde girişi 0. Kenara en yakın mesafe raporlanır. Hedef tehlikenin ötesindeyse dolaşma ya da gerekçeli `failed`/`partial`. |
| RT-4 | Görülmemiş zemine durma mesafesi içinde ileri sürülmez. | Görülmemiş hücre durma bölgesindeyse ileri hız 0 (ya da sürünme hızı); kapı testi. |
| RT-5 | Devrilme bekçisi: roll/pitch uyarı sınırında yavaşlar, durma sınırında durur ve yalnız güvenli yöne (geri, eğimden aşağı) harekete izin verir. | Test kancasıyla eğim verilir; hız sınırlanır/sıfırlanır; kayıt. |
| RT-6 | Merdiven çıkma ve inme (tank bunu yapabilecek tasarımla gelecek): merdiven tespit edilir, ayrı "merdiven kipi" düz ve dik hizalanmış yaklaşım, sabit düşük hız ve sürekli roll denetimi ile çıkar/iner. Merdivenin açık kenarından (boşluk) düşmez. | Merdiven parkurunda çıkış ve iniş `SUCCEEDED`; açık kenar poligonuna giriş 0; en büyük roll sınır altında. |
| RT-7 | Basamak/kaldırım: sınır altı basamak aşılır, sınır üstü engel sayılır. | İki yükseklikte basamak; doğru sınıflama. |
| RT-8 | Taşlık zemin: tek tek kayalar ve pürüzlülük maliyet olarak girer; aracı takan kaya engel sayılır. | Kayalık parkurda hedef `SUCCEEDED`, takılma yok. |
| RT-9 | Mayın-farkında tarama eğimli arazide de çalışır. Eğim veya negatif engel yüzünden girilemeyen zemin taranmış sayılmaz; `partial` ayrıntısında gerekçesiyle yazılır. | Eğimli poligonda tarama; erişilemez alan ayrı nedenle raporlanır. "safe/clear" yok. |
| RT-10 | Yerelleştirme ve harita eğimde bozulmaz (GLIM 3B; `map` yükseklikle). | Eğim parkurunda konum hatası ölçülür (EXP_SLAM ailesi). |

Sözleşme: ROS 1.4.0 / MQTT 1.1.0 / payload 1.0.0 korunur. `/mapping/traversability` anlamı aynı kalır (0–99 maliyet, 100 geçilmez, −1 bilinmiyor). Yeni konu, frame ya da alan gerekirse önce ADR.

## 3. Tehlike türleri ve nasıl görülür

| Tür | Örnek | LiDAR'da nasıl görünür | Tespit yöntemi |
| --- | --- | --- | --- |
| Pozitif engel | kaya, kutu, ağaç | zeminden yükselen noktalar | mevcut engel bandı (`map_projection`) |
| Eğim | yamaç, rampa | düzgün yükselen/alçalan zemin | zemin yüksekliğinin yerel gradyanı → yokuş ve yan eğim ayrı (aracın gideceği yöne göre) |
| Basamak | kaldırım, merdiven basamağı | iki düz yüzey arasında ani yükseklik farkı | komşu zemin hücreleri arası adım yüksekliği; sınır altı maliyet, üstü geçilmez (merdiven kipi hariç) |
| Negatif engel | çukur, hendek, uçurum, merdiven boşluğu | kenarın ötesinde ya hiç nokta yok ya da çok aşağıda zemin | (a) aşağı adım: komşu hücre yüksekliği adım sınırından fazla düşer; (b) gözlenen kenarın ötesindeki görülmeyen hücre ("gölge"); (c) beklenen zemine çarpması gereken ışının hiç dönmemesi ya da çok uzaktan dönmesi |
| Pürüzlülük | taşlık, gevşek kaya | küçük, sık yükseklik değişimi | mevcut pürüzlülük maliyeti |

Literatürün ortak gözlemi: negatif engel genelde doğrudan görülemez, haritadaki boşluktan çıkarılır. Gözlenen hücreye komşu görülmemiş hücre tehlike sayılır. Bakış açısı yüzünden tespit mesafesi kısalabilir, çoğu zaman aracın durma mesafesine kadar ([Virtual Surfaces, arXiv 2010.16018](https://ar5iv.labs.arxiv.org/html/2010.16018); [Autonomous Spot, arXiv 2010.09259](https://arxiv.org/pdf/2010.09259)). Bu yüzden hız, negatif engelin görülebildiği mesafeye göre sınırlanmalıdır (RT-4).

## 4. Tasarım (sahip: Rover Core)

1. **Harita (`rover_navigation/map_projection`):**
   - Hücre başına zemin yüksekliği zaten var (yerel en düşük dönüş).
   - Eklenecek: aşağı/yukarı adım yüksekliği; yönden bağımsız en büyük eğim ile birlikte yön bilgisi; negatif engel sınıfı (aşağı adım ve gölge).
   - Uçurum gölgesi: LiDAR'ın gördüğü son zemin hücresinin ötesinde, ışınların zemine düşmesi gereken ama düşmediği hücreler. Görülmemiş hücrenin tamamı engel yapılmaz (açık alan keşfi bozulur). Yalnız gözlenen bir **aşağı kenara** komşu ve onun ötesindeki görülmemiş bant geçilmez olur.
2. **Nav2:**
   - Global planlayıcı `allow_unknown` yalnız aracın yakınından uzaktaki bilinmeyen için anlamlı kalır.
   - Negatif engel ve gölge bandı 100 (geçilmez) olarak gelir; planlayıcı dolaşır.
   - Kontrolcü hız sınırı: görüş mesafesine bağlı (Nav2 speed filter ya da `rover_vehicle` hız tavanı).
3. **`rover_vehicle` kapıları (son savunma):**
   - Mevcut ön engel kapısı ve geri harita kapısı korunur.
   - Yeni **ileri harita kapısı:** durma bölgesindeki hücreler geçilmez ya da görülmemişse ileri hız 0. Sürünme istisnası ADR ile.
   - Yeni **devrilme bekçisi:** IMU'dan roll/pitch; uyarı sınırında hız tavanı, durma sınırında sıfır. Yalnız roll/pitch'i azaltan yöne izin.
   - Teleop da aynı kapılardan geçer (mevcut zincir).
4. **Merdiven kipi:**
   - Merdiven, haritada düzenli basamak dizisi olarak tanınır (eşit aralıklı, eşit yükseklikli adımlar).
   - Kip yalnız tanınmış merdivende ve hedef merdivenin üstünde/altındaysa açılır.
   - Akış: merdivene dik ve ortalı hizalanma → sabit düşük hız → roll denetimi (sapma sınırında dur) → sahanlıkta normal kipe dön.
   - Açık kenar (boşluk) negatif engel olarak geçilmez kalır.
   - Basamak kenarında kayma ve geriye devrilme bilinen başlıca risklerdir ([IJARS 2013](https://journals.sagepub.com/doi/pdf/10.5772/52850); [JPL otonom merdiven](https://robotics.jpl.nasa.gov/media/documents/IJCV-IJRR-STAIRCLIMBING.pdf)). Simülasyon sürtünmesi ve kütle merkezi doğrulanmadan bu bir simülasyon kanıtıdır.
5. **Tarama (`rover_survey`):** girilemeyen zemin nedenleri (engel, erim dışı, rota, keep-out) yanına "eğim/negatif engel" eklenir; tarama `partial` ayrıntısında görünür. Dedektörün eğimde zemine yüksekliği ve açısı ayrıca ölçülür. Mayın-farkında kurallar değişmez.

### 4.1 Uygulama durumu (2026-11-24)

Yapıldı (EXP_TERRAIN_002 r15 PASSED, düzlükte çukur/hendek etrafından dolaşma, giriş 0, düşüş 0):

- harita: basamak/düşüş kenarı, yakın görüş gölgesi, aracın bastığı zemin, oylanmış zemin, halka boşluğu doldurma;
- `rover_vehicle` ileri harita kapısı.

Konum zincirinde bulunan iki temel sorun da düzeltildi (ADR "R16 Zorlu Arazide Konum ve Harita Düzeltmeleri"):

- düzleme: roll/pitch/z EKF'den;
- GLIM kırpması: zemin bandının altı da eşleştirmeye girmez.

Sırada: devrilme bekçisi, eğim parkurunda otonom gir-çık (P1), merdiven kipi (palet tasarımına bağlı; EXP_TERRAIN_001 C), eğimli tarama, 3B yüzeyli dağ dünyası (P3).

Simülasyon fizik bulgusu (EXP_TERRAIN_001), L1 stadyum palet:

- yokuş ≤ 30° (35° çıkılamaz);
- basamak ≤ 8 cm;
- merdiven yok.

## 5. Yer tutucu araç sınırları (simülasyon)

Gerçek değerler Ahmet Bağcı / Sümeyye Sultan Çetinkaya'nın mekanik verisinden ve fiziksel ölçümden gelir (`_shared/HANDOFF.md`). O zamana kadar aşağıdaki değerler **yalnız simülasyon yer tutucusudur**. Tek kaynakları uygulamada bir yapılandırma dosyası olur; burada kopyası durmaz.

| Büyüklük | Neden gerekli | Durum |
| --- | --- | --- |
| Tırmanılabilir en büyük yokuş (pitch) | RT-1/RT-2 | TBD (mekanik); sim yer tutucu |
| Dayanılabilir en büyük yan eğim (roll) | RT-2/RT-5 | TBD; sim yer tutucu |
| Devrilme uyarı / durma açıları | RT-5 | TBD (kütle merkezi ve iz genişliğinden); sim yer tutucu |
| Aşılabilir en büyük basamak | RT-7 | TBD (palet ön yüksekliği, flipper varsa); sim yer tutucu |
| Merdiven: en büyük basamak yüksekliği, en küçük basamak derinliği, en büyük merdiven açısı | RT-6 | TBD (yarışma kuralı + mekanik); sim yer tutucu |
| Durma mesafesi (hız başına, eğimde) | RT-4 | TBD (fiziksel ölçüm); sim ölçümü ayrı |
| Kütle merkezi yüksekliği ve konumu | RT-5/RT-6 | TBD (CAD) |

## 6. Ölçütler (her tehlike için)

- Gövdenin tehlike poligonuna girişi (gerçek konumdan; hedef 0).
- Kenara en yakın gövde mesafesi.
- Görev sonucu: `SUCCEEDED` (dolaşarak) ya da gerekçeli `failed`/`partial`; asla sessiz takılma.
- En büyük roll/pitch, kayma (komut hızı ile gerçek hız farkı), süre.
- Haritada tehlikenin tespit edildiği mesafe (kenardan).
- Her senaryo 3 tekrar; eşikler koşudan önce test dosyasında sabit (TEST_AND_EXPERIMENT_STANDARD).

## 7. Sınırlar

- Simülasyon, gerçek palet-zemin etkileşimini, gevşek toprak/çakıl kaymasını, kaya devrilmesini ve gerçek durma mesafesini doğrulamaz. Simülasyon kanıtı fiziksel güvenlik kanıtı değildir.
- "Geçilebilir" yalnız navigasyon anlamındadır; mayın-farkında anlamda "güvenli/temiz" demek değildir.
- Fiziksel otonom hareket kapısı (H2/H3) kapalıdır; bu belge onu açmaz.
