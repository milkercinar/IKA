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

## Yorum

## Karar
