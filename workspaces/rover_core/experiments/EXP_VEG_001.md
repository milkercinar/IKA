# EXP_VEG_001 — Yüksek ot ve içine gizlenmiş sert kazıklar (V1/V2)

## Deney Başlığı

Kaynak tarama ve yöntem: [VEGETATION_TRAVERSABILITY.md](../../../docs/15_research/VEGETATION_TRAVERSABILITY.md). Oğuzhan (2026-12-02): "Otu engelden ayırma işi çok önemli ... bazı otlar yerden epey yüksek de olabilir. Bunlarda hareket edebiliyor olmak lazım."

Parkur (dünya `rough_terrain_v0.7`, `courses.tall_grass_field`; değerler simülasyon yer tutucusu):

- Başlangıç `tall_grass_field` (137, 104), şeridin 3 m batısında.
- 16 × 6 m şerit (x 140–156, y 101–107): m²'de 6 demet, demette 10 ince sap (yarıçap 4 mm), 0.4–1.0 m. Yalnız görsel, çarpışmasız: LiDAR görür, palet içinden geçer. Gazebo otu eğemez ya da ayıramaz.
- Ot içinde 4 sert kazık (çarpışmalı silindir): yarıçap 0.015–0.03 m, boy 0.4–0.8 m, (144.5, 102.0), (148.5, 105.8), (151.5, 103.2), (154.5, 105.5).
- Çevrede kendi tohumlu konum nesneleri (19 ağaç, 10 kaya); v0.6 nesnelerinin hiçbiri yer değiştirmedi (birim testi).

Ölçülenler (`test_sim_terrain_tall_grass`, `lane_course.py`): şerit sonu ve dönüş hedef hatası (gerçek konumla), ot hücrelerinin geçilmez payı, her kazık için haritada geçilmez mi ve gövdeyle en yakın açıklık (≤ 0 → temas).

## Hipotez

Aşama 1, keşif (sayılmaz, eşik yok; 2026-12-02, `ika-r8gpu`):

- Bugünkü harita (yalnız geometri) yüksek otu engel sayar; araç şeride giremez ya da içinde sıkışır.
- Kazıklar (0.4–0.8 m, ince) haritada geçilmez görünür.
- Kayıt (LiDAR + TF + gerçek konum) V1 geçirgenlik yönteminin çevrimdışı geliştirilmesi için alınır.

Aşama 2 (V1 uygulandıktan sonra, sayılı koşulardan önce burada sabitlenecek): istenen davranış, geçme ölçütleri (şerit sonu/dönüş hedef hatası, kazık teması 0, kazıkların geçilmez kalması), koşu sayısı.

Mayın kuralı: ot belirti gizleyebilir; otun altındaki "belirti yok" zemin asla "güvenli / temiz / mayınsız" değildir. Geçilebilir örtü yalnız hareket iznidir.

## Ortam

Gazebo

- Experiment ID: EXP_VEG_001
- Tarih: 2026-12-02 –
- Araştırmacı: Oğuzhan Elmas, insan sahibi Oğuzhan Elmas
- Git: `feature/platform-gpu-native-humble`
- Kapsayıcı: `ika-r8gpu` (ekran kartlı, EXP_PERF_001)

## Sonuçlar

Keşif 1 (`a3df756`, açık şerit, 2 koşu, `ika-r8gpu`):

- İki koşu da `PASSED` (şerit sonu 0.16 m, dönüş 0.23 m), ama araç otun **içinden değil kenarından** dolaştı: ot hücrelerinin %34'ü geçilmez; kazıklara en yakın gövde açıklığı 2.1 m.
- Kazıkların dördü de geçilmez işaretli.
- Sonuç: açık şerit "otun içinden geçebiliyor mu" sorusunu ölçmüyor. Parkur dört yandan 0.6 m'lik duvarla kapatıldı (`a3df756` sonrası); başlangıç ve hedef içeride, tek yol otun içinden.

Çevrimdışı geçirgenlik (kayıt `bag1`, gerçek konum, 5 cm voksel; her voksel için ışının bittiği ve içinden geçtiği tarama sayısı):

- Çarpma oranı (çarpma / (çarpma + geçiş)), ortanca ve %90: kazık 0.35 / 0.75, ot 0.13 / 0.32.
- Kazık hücrelerinin çoğunu (5/7) "sert" yakalayan eşik (0.4), ot hücrelerinin %32'sini de sert sayıyor. 10 cm vokselde ot daha da "sert" görünüyor (0.3 eşiğinde %85).
- Ara sonuç: ince (3–6 cm) sert kazık ile sık ot demeti, LiDAR geometrisi ve geçirgenliğiyle güvenilir ayrılmıyor (literatürle uyumlu). Kalın sert engellerin (gövde, kaya) ayrımı ayrı ölçülüyor.

Keşif 2 (kapalı şerit, 1 koşu, kayıt `bag2`):

- `ABORTED`: plan bulunamadı. Ot hücrelerinin %42.5'i geçilmez; duvarlar kapalı olduğu için başka yol yok.
- Sonuç (taban çizgisi): bugünkü sistem yüksek otun içinden geçemiyor.

Engel geri çağırma denetimi (haritalama dünyası, ot yok; kayıt `veg3/bag1`, 267 tarama, `74c37ec`, `veg_recall.py`):

- Aday: üstü ≥ 0.20 m, yolun 10 m içinde ve gözlenmiş 33 çarpışma nesnesi.
- `8036bc8` kuralı (oran 0.8, yatay genişlik 2): **33/33** engel 0.3 m içinde sert hücre aldı. Nesnelerden 0.5 m'den uzakta sert hücre **0** (düz "≥ 3 çarpma" kuralında 71). Genişlik 3 ile 30–31/33.

Geniş sert yüzey kuralı (`wide_solid_cells`, `8036bc8`) — **düzeltme (2026-12-02 13:20):**

- `8036bc8` kaydı "ot hücrelerinin %0.9'u sert" diyordu. Bu sayı kuralın eski 2×2 blok sürümüne aitti. Commit'lenen yönlü sürüm (x, y, köşegen; 2 voksel) aynı kayıtta otun **212/2177'sini (%9.7)** sert sayıyor. Kural bu yüzden değiştirildi (aşağıda); `wide_solid_cells` kaldırıldı.
- Kayıtlar: ot şeridi `veg1/bag2` (kapalı şerit, araç başlangıçta kaldı), haritalama dünyası `veg3/bag1` (ot yok, 267 tarama, `74c37ec`).
- Kural çeşitleri (araçlar `veg_rules.py`, `veg_comp.py`, `veg_hybrid*.py`; tüm ışınlar, gerçek konum, düz zemin):
  - Yalnız yatay genişlik (2 voksel): ot %7–10 sert, engeller korunuyor.
  - Dikey yüz (2×2, 2×3, 3×2 voksel): ot %0–3 sert, ama 0.2–0.45 m'lik kubbe kayalar ve çalılar kaçıyor (geri çağırma 23–28/37). Güvenlik nedeniyle elendi.
  - 3B bağlı küme genişliği (≥ 5 voksel = 0.25 m): ot %0.8 sert. Kaçırılan engellerin hepsi alçak (üstü ≤ 0.43 m).
- Seçilen kural (V1, `terrain_hazards.cover_classify` + `PermeableCover`; simülasyon yer tutucusu):
  - Hücre ancak geometrik kuralla engel bandındaysa açılabilir.
  - **Sert:** bant içinde 26-komşulu sert voksel kümesi (≥ 2 çarpma, oran ≥ 0.8) yatayda ≥ 5 voksel; çevresine 2 hücre (0.4 m) pay. Pay, kubbe kenarlarının "geçirgen" okunmasını önlüyor.
  - **Örtü:** sert değil, olumlu geçirgenlik kanıtı var (gövde yüksekliğine kadar bantta ≥ 20 geçiş ve sütundan ≥ 3 ayrı taramada geçiş; çarpma payı ≤ 0.3) ve dönüşlerin üstü ≥ 0.25 m. Daha alçak şeyler bugünkü kuralla kalır.
  - **Kararsız / görülmemiş:** kanıt yetersiz. `cover_uninspected_cost < 0` ise bugünkü gibi geçilmez.
- Düğüm ayarlarıyla (tarama başına 4000 ışın, 12 m kayan pencere; düğüm varsayılanı 16 m; `veg_node_eval.py`):
  - Ot şeridi: 1682 geometrik engel hücresinin 1439'u örtü, 139'u sert/örtü değil, 104'ü kararsız; kazıklar 0/5 sert. 0.30 m gövde payıyla şerit geçilebilir, 0.45 m ile geçilemez.
  - Haritalama dünyası: örtü kuralı **hiçbir engeli tamamen açmadı**; engellerden 0.5 m'den uzakta örtü hücresi 0.
  - Kalan risk: 2 engelin kenarında 2'şer hücre örtü oldu. Biri büyük kutunun yalnız sıyırma açısıyla görülen güney yüzü, öteki 0.25 m'lik kubbe kaya. Kutu yüzü doğrudan görülünce sertleşir; kayıt bunu göstermiyor.
- Tarama başına maliyet (bu dizüstü): 4000 ışın ≈ 40 ms, tüm ışınlar (59 bin) ≈ 550 ms. Orin NX bütçesi P3'te ölçülecek.
- Uzak ot ayrıca bir sorun: pencere ±6–8 m, menzil 10 m. Daha uzaktaki ot hücreleri incelenmemiş kalıyor; "incelenmemiş = geçilmez" politikasında planlayıcı yine yol bulamaz. Seçenek `cover_uninspected_cost`: incelenmemiş engel hücresini pahalı ama açık yapar. Bu bir navigasyon politikası kararıdır; araştırma belgesi §4'e eklendi.

Keşif 3 (`c63ef3b`, kapalı şerit, 1 koşu, sayılmaz; yalnız kapsayıcı kopyasında `permeable_cover: true`, `cover_uninspected_cost: 0.95`; kayıt `veg4/bag1` + harita katmanları):

- Ot hücrelerinin geçilmez payı %42.5 → **%6.7**. Planlayıcı otun içinden yol buldu, araç hareket etti.
- Araç şeridin girişinde (x ≈ 139) kaldı. 97 sn sonra `ABORTED` (planlayıcı: geçerli yol yok); dönüş hedefi 0.27 m.
- İki engel:
  - `rover_vehicle` ön durdurma bölgesi 5 kez ileri hareketi kesti (3–14 tarama noktası). Güvenlik zinciri kararı gerekiyor.
  - Haritada aracın 3–5 m önünde dağınık "sert" kümeler kaldı: şeritte 140 hücre LETHAL, 239 COVER, 626 incelenmemiş. Aralarındaki koridor gövdeye dar.
- Kök neden (katman incelemesi): yakındaki demetler çok ışın alıyor. Sapların vokselleri "sert" sayılıyor ve demet 0.25 m'lik bir kümeye bağlanıyor. Kayıtlı çevrimdışı veride araç otun dibine hiç gelmemişti; bu yüzden görünmedi.
- Sonraki: kümenin kapladığı bölgedeki çarpma payıyla örtme ölçüsü (kaya ışını keser, demetin arasından ışın geçer). Bu kayıt ve haritalama dünyasıyla çevrimdışı denenecek.

Çevrimdışı ayar, keşif 3 kaydıyla (`veg4/bag1`, araç otun dibinde; `veg_node_eval.py`):

- Örtme ölçüsü (kümenin kutusunda çarpma payı ≥ eşik): **reddedildi**. Haritalama dünyasında örtüye dönen engel hücreleri arttı, 0.6'da bir kaya tamamen açıldı; otta kazanç küçük.
- En küçük sert küme genişliği 5 → **6 voksel (0.30 m)**:
  - Ot (`veg4/bag1`): kesin geçilmez 188 → 103; incelenmemiş açık politikada şerit 0.45 m payla geçilebilir.
  - Haritalama dünyasında örtüyle açılan engel 0. 7 vokselde 1 kaya açılıyor; bu yüzden 7 reddedildi.
  - Ot (`veg1/bag2`): değişmedi.
- İnce ama sert nesneler (< 0.30 m) küme kuralına değil, hücre çarpma payı kuralına kalıyor: ışını kesen bir direk hücresi geçirgen sayılmaz.

Keşif 4 (sayılmaz, ölçüm; 2026-12-02 akşam): engelin haritada mı yoksa güvenlik zincirinde mi olduğunu ayırmak için yalnız kapsayıcı kopyasında:

- 4a: örtü açık + ön durdurma bölgesi kapalı (`front_stop_min_points` çok büyük) + Nav2 tarama katmanı kapalı.
- 4b: örtü açık + ön durdurma kapalı + tarama katmanı açık.
- Ürün değişikliği değildir; güvenlik zinciri kararı (Oğuzhan, ADR) için veri. Eşik yok.

Keşif 4 sonuçları (`5f9b707` + yalnız kapsayıcı kopyasında örtü açık, incelenmemiş 0.95, ön durdurma kapalı):

- 4a (tarama katmanı da kapalı):
  - Araç otun içinde 13.7 m ilerledi (x 150.7 / 156). Hedefe 7.4 m kala `ABORTED`; dönüş de `ABORTED` (sıkıştı).
  - Kazık teması 0. Kazık 2'ye gövde açıklığı 0.14 m; kazık haritada sert küme olarak göründü.
  - Son katman: şeritteki engel hücrelerinin 541'i kesin geçilmez, 941'i örtü. Araç otun içindeyken yakın demetler yine sert kümeye bağlanıyor.
- 4b (tarama katmanı açık): araç şeridin girişinde (x 140.0) kaldı; dönüş 0.25 m.
- Sonuç:
  - Otun girişinde aracı Nav2 tarama katmanı (1 m içi) ve ön durdurma bölgesi durduruyor. Bunlar güvenlik zinciri kararıdır (Oğuzhan, ADR).
  - İkisi kapalıyken bile harita, araç otun içine girince yakın demetleri sert sayıyor. Bu V1'in açık işi.

Çevrimdışı, keşif 4 kayıtlarıyla (2026-12-02 akşam; `veg_node_eval.py`, gövde süzgeci eklendi — önceki çalıştırmalarda aracın kendi gövdesi yol üstünde sahte engel üretiyordu):

- Reddedildi: en az N voksellik küme şartı (bir engel açılıyor).
- Eklendi (`low_top_max_share` 0.05): tepe yüksekliği < 0.25 m olan hücre, ancak dönüşlerin ulaştığı yüksekliğe kadar ışınları gerçekten durduruyorsa (pay > 0.05) alçak kaya kuralına kalır. Birkaç alçak isabetin çok sayıda geçişle birlikte olduğu ot dipleri örtü olur.
- Son durum (gövde süzgeçli):
  - Haritalama dünyasında örtüyle açılan engel 0; uzak örtü hücresi 0.
  - Ot: başlangıç kaydında şerit 0.30 m payla geçilebilir. Araç otun içindeyken (`veg5/baga`) 0.30 m'de geçilebilir, 0.45 m'de değil; kesin geçilmez 554.
- Açık iş: otun içindeki geçilmez hücrelerin kaynağı; sonraki oturumda hücre dökümüyle.

## Yorum

## Karar
