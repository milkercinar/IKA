# Ot ve örtü içinden sürüş: kaynak taraması ve TURAN BARS için yöntem önerisi

Durum: 2026-12-02 araştırma + öneri (ekip, Oğuzhan Elmas'ın isteği: "Otu engelden ayırma işi çok önemli ... bazı otlar yerden epey yüksek de olabilir. Bunlarda hareket edebiliyor olmak lazım"). Uygulama kararı değildir; uygulama dilimleri aşağıda, her biri deney kaydıyla.

## 1. Sorun

- R18 ot şeridi (EXP_ROBUST_004): 10–40 cm'lik seyrek demetler haritada "geçilmez" sayılıyor; araç dönüşte demetlerin arasında sıkışıyor (C2'de 8/10). Gerçek arazide ot çok daha sık ve 1 m'ye kadar yüksek olabilir: bugünkü harita kuralıyla araç yüksek otlu alana hiç giremez.
- Bugünkü kural yalnız geometri: zeminden 0.15–1.2 m yüksekte, yeterli sayıda taramada dönüş veren hücre engeldir. Tek bir ot demeti ile ince sert bir kazık bu kurala göre aynı görünür.
- 2B tarama katmanı (Nav2 `obstacle_layer`, 1 m içinde) ve araç düğümünün ön durdurma bölgesi de otu engel görür.

**Mayın kuralı değişmez:** ot belirti gizleyebilir. "Geçilebilir örtü" yalnız *hareket* izni demektir. Otun altındaki zemin "güvenli / temiz / mayınsız" sayılmaz; tarama kanıtı otlu hücrede "örtü altında, belirsiz" olarak kalır.

## 2. Literatürde ne yapılıyor

| Yaklaşım | Fikir | Güçlü yanı | Zayıf yanı |
|---|---|---|---|
| **Işın geçirgenliği (permeability)** | Her voksel için ışının *çarptığı* ve *içinden geçtiği* tarama sayısı tutulur. Ot gibi seyrek yapılar ışını çoğunlukla geçirir; kaya, gövde, direk geçirmez. ForestTrav ve 2025 bitki örtüsü çalışması bunu voksel istatistiği olarak kullanıyor [1][2][3] | Yalnız LiDAR, kalibrasyon istemez, simde de anlamlı | İnce ama sert bir kazık da çoğu ışını geçirebilir; sık ve yüksek otta geçirgenlik düşer |
| **Destek yüzeyi tahmini** | Otun altındaki gerçek zemin, ottan sızan en alçak dönüşlerden ve çevre zeminden kestirilir; ot zemin değil "örtü" sayılır. ANYmal "Seeing Through the Grass" [4] | Yüksek otta bile basılacak zemini verir; çukur/hendek kuralı korunur | Sık otta zemin dönüşü azalır, tahmin belirsizleşir |
| **Yansıma / yoğunluk (intensity)** | Bitki, toprak ve taş farklı yansıtır. Wurm vd.: çimde ~%100 doğruluk [5][6]; Viswanath vd.: önce menzil ve geliş açısına göre kalibrasyon şart [7] | Tek taramada bile sinyal | Algılayıcıya özel kalibrasyon; ıslaklıkta değişir; simde gerçekçi değil |
| **Çift dönüş (dual return)** | Bir ışın önce ottan, sonra arkasındaki zeminden döner: geçirgenliğin doğrudan kanıtı | Tek taramada geçirgenlik | Algılayıcı desteği gerekir (Airy dual return destekliyor [8]); sim desteklemez |
| **Kamera + anlam** | Görüntü sınıflandırıcı ot / çalı / ağaç ayırır, harita maliyetine yazılır. VERN [9]; LiDAR etiketiyle kendini eğiten kamera: ALTER [10], WayFASTER [11], Wild Visual Navigation [12] | Ot/kazık/çalıyı renk ve dokuyla ayırır | Işık, mevsim; eğitim verisi; R17 kamera düzeni gerektirir |
| **Etkileşimle öğrenme** | Araç otun içine girer, paletin direnci ve gövde eğimi "geçilebilir"i doğrular; geçtiği yol geçilebilir etiketi olur [3][11] | Gerçek araca özgü, kendini düzeltir | İlk geçiş riskli; kötü sonuç pahalı |

Ortak sonuç: yalnız geometri yüksek otu engel sanar; en sağlam sistemler **geçirgenlik + destek yüzeyi** ile başlar, **kamera** ve **çift dönüş/yoğunluk** ile ayrımı sağlamlaştırır, **etkileşim** ile doğrular.

## 3. TURAN BARS için önerilen yol (dilimler)

Her dilim ayrı deney kaydıyla; eşikler koşudan önce.

**V1. Geçirgenlik ve destek yüzeyi (yalnız LiDAR, sim + gerçek):**
- Uygulama (2026-12-02, `map_projection`, `permeable_cover: false` varsayılan): kural ve çevrimdışı sonuçlar [EXP_VEG_001](../../workspaces/rover_core/experiments/EXP_VEG_001.md). Hücre örtü sayılırsa `/mapping/traversability` ona `cover_cost` verir. `/mapping/map` geometrik engeli korur. Basamak, gölge ve dik eğim hücreleri hiç açılmaz.
- `map_projection` her taramada ışın yolu üzerindeki vokselleri sayar: *içinden geçti* (ışın daha ileride döndü) ve *çarptı*. Sayım, LiDAR'a yakın (≤ 6–8 m) bölgede ve seyreltilmiş ışınlarla yapılır (maliyet).
- Engel bandındaki bir hücre: çarpma oranı yüksek ve geçiş az → **sert engel** (bugünkü gibi geçilmez). Çarpma oranı düşük, ışınlar sürekli içinden geçiyor ve altında zemin görülüyor → **geçirgen örtü**: pahalı ama geçilebilir maliyet, yükseklik sınırıyla (örn. ≤ gövde altı + itme payı, araç ölçüsüyle belirlenir, uydurulmaz).
- Zemin, örtünün altından sızan dönüşlerden ve çevreden kestirilir: çukur/hendek ve basamak kuralları otun altında da çalışmaya devam eder.
- 2B tarama katmanı ve ön durdurma bölgesi aynı ayrımı kullanmalı. Yoksa harita izin verse bile Nav2 ve araç düğümü otu engel görür. Seçenek: tarama katmanı yerine haritadan gelen sert engel katmanı, ön durdurma bölgesinde sert/geçirgen ayrımı.
- Risk ve ölçü: ince sert kazık/direk geçirgen sanılabilir. Test düzeneğine kasıtlı olarak otun içinde sert kazıklar (2–5 cm) ve tel konur; "yanlış geçilebilir" oranı ayrıca ölçülür ve eşiği koşudan önce yazılır. Paletin önündeki bu tür küçük nesnelerin fiziksel etkisi (devirir mi, takılır mı) gerçek araçta ölçülene kadar ihtiyatlı kalınır.

**V2. Sim gerçekçiliği:**
- Bugünkü ot: görsel, çarpışmasız ince silindir demetleri (seyrek). Eklenecek: 0.4–1.0 m **yüksek ve sık ot** şeridi, otun içinde **gizli çukur** ve **sert kazıklar**. Gazebo otu bükemez; palet içinden geçer (çarpışmasız), bu sınır kayda yazılır.

**V3. Gerçek algılayıcı sinyalleri (fiziksel H hattı):**
- Airy çift dönüş ve yoğunluk: menzil/açı kalibrasyonu, ot/toprak/taş yoğunluk dağılımı (gerçek kayıtla). Simde karşılığı yok; yalnız gerçek profilde.

**V4. Kamera (R17 ile birlikte):**
- R17'nin çoklu kamera düzeni ve renkli haritası üstüne ot/çalı/ağaç sınıfı (örn. hazır görsel temsil + LiDAR'ın kendi etiketiyle çevrimiçi uyarlama, ALTER/WVN tarzı). İlker'in algılama hattıyla ortak.

**V5. Etkileşim doğrulaması:**
- Örtüye girerken palet akımı/kayma ve gövde eğimi izlenir; beklenmeyen direnç → dur, geri çekil, hücre sert engel olarak işaretlenir.

## 4. Karar noktaları (Oğuzhan)

- **Güvenlik zinciri (ADR gerekir):** Otu haritada geçilebilir yapmak yetmez. Otu engel sayan iki katman daha var:
  - Nav2 2B tarama katmanı (`/sensors/lidar/scan`, 1 m içinde): iç bir süzgeçli tarama ile beslenebilir ya da kaldırılıp haritaya bırakılabilir.
  - `rover_vehicle` ön durdurma bölgesi (R8 kilidi, ADR 2026-11-11): önündeki tarama noktalarında ileri hareketi keser; yüksek otta araç hiç ilerleyemez.

  Ölçüm (EXP_VEG_001 keşif 3, örtü açık): harita otu açtı (geçilmez pay %42.5 → %6.7). Ama ön durdurma bölgesi 97 sn içinde 5 kez ileri hareketi kesti; araç şeridin girişinde kaldı. Keşif 4 (yalnız sim kopyası): ikisi kapalıyken araç otun içinde 13.7 m ilerledi; tarama katmanı açıkken yine girişte kaldı. Ön durdurma bölgesi ve tarama katmanı otun girişinde birlikte engel oluyor.

  Seçenekler: (a) haritada "geçirgen örtü" sayılan hücrelerdeki noktaları ön bölge sayımından düşmek; (b) örtüde düşük hız + uzun duruş mesafesi ile ön bölgeyi daraltmak; (c) ön bölgeyi yalnız "sert" sınıflı noktalara uygulamak. Her biri ince sert nesneyi kaçırma riskini güvenlik kilidine taşır; karar Oğuzhan'ın, ADR ile.

- **İncelenmemiş engel politikası (navigasyon kararı):** V1 otu yalnız aracın ~6–8 m yakınında inceleyebiliyor (ince voksel penceresi, LiDAR yoğunluğu). Uzaktaki ot bugünkü gibi geçilmez kalırsa, geniş otlu alanda planlayıcı hiç yol bulamaz. `map_projection` parametresi `cover_uninspected_cost` (varsayılan kapalı, `< 0`): incelenmemiş engel hücresini pahalı ama açık yapar. Planlayıcı yaklaşır; araç yakına gelince hücre ya örtü olur ya da sert kalır (yeniden plan). Bedeli: uzaktaki gerçek engeller de geçici olarak "açık" planlanır; yakın güvenliği yerel harita ve güvenlik zinciri sağlar. Karar Oğuzhan'ın.
- V1'in geçilebilir örtü yükseklik sınırı: aracın gövde altı yüksekliği ve önündeki modülün (zemin dedektörü) çarpma payı CAD/ölçümle gelmeli; gelene kadar sim yer tutucusu açıkça etiketli.
- Sert kazık/tel için kabul edilebilir "yanlış geçilebilir" oranı (koşudan önce).
- V4'ün R17 ile birleştirilmesi.

## 5. Karar (2026-12-03) ve açık iş

Oğuzhan: "şimdilik otu gevşetmeyelim, ileride belki görüntü işleme ile 3b renkli lidar içinden bir çözüm buluruz"; "ileride ot problemini çözmemiz gerektiğini de yaz aklımızdan çıkmasın". Güvenlik zinciri (Nav2 tarama katmanı, ön durdurma bölgesi) ve `cover_uninspected_cost` olduğu gibi kalır. V1 bayrak arkasında, varsayılan kapalı. **Açık iş:** R17 renkli 3B bulut + görüntü işleme ile ot/kazık ayrımı. Bu çözülmeden araç yüksek otun içine girmez.

## 6. Gece 2026-12-03/04: alçak ot için tek ayar (EXP_VEG_002)

Oğuzhan: "bir yere kadar ot varsa mesela 10 cm falan üzerinden geçebilsin ya da bir ayarı olsun".

- **Tek ayar:** `map_projection.yaml` `obstacle_min_height_m` (aşılabilir yükseklik). Haritanın engel bandı, Nav2 tarama katmanı ve `rover_vehicle` ön durdurma bölgesi bundan türer (`scan_projection.launch.py`). Biri değişip öteki eski kalamaz.
- **Sonuç (bugünkü 0.15 m):** 5–12 cm'lik sık ot şeridi, içinde 3 saklı sert kazıkla, 5/5 geçildi. Ot hücrelerinin %0.3–0.4'ü geçilmez; kazıklara temas 0.
- **Ayar ne değildir:** 0.15'in üstüne çıkarmak, o yükseklikteki sert taşı ve kütüğü de "zemin" yapar.
  - Simdeki gövde altı açıklığı 0.10 m. Bugünkü 0.15 bile bundan büyük; gerçek değer CAD/ölçümle seçilmeli.
- **Yüksek ot** (0.15 m üstü) için §5 kararı geçerli; gece değiştirilmedi.
- Mayın kuralı: ot belirti gizleyebilir; otun altı "güvenli / temiz / mayınsız" değildir.

## Kaynaklar

1. ForestTrav: 3D LiDAR-only forest traversability estimation (IEEE Access 2024). https://arxiv.org/abs/2305.12705
2. ForestTrav (ResearchGate). https://www.researchgate.net/publication/378734038_ForestTrav_3D_LiDAR-only_Forest_Traversability_Estimation_for_Autonomous_Ground_Vehicles
3. Online adaptive traversability estimation through interaction for unstructured, densely vegetated environments (2025). https://arxiv.org/pdf/2502.01987
4. Seeing Through the Grass: semantic pointcloud filter for support surface learning (ANYmal). https://arxiv.org/pdf/2305.07995
5. Wurm vd., laser reflectivity for vegetation detection (2013). https://www.ipb.uni-bonn.de/wp-content/papercite-data/pdf/wurm13ras.pdf
6. Wurm vd., terrain classification from 3D scans (2009). https://www.ipb.uni-bonn.de/wp-content/papercite-data/pdf/wurm09iros.pdf
7. Using LiDAR intensity for robot navigation (2023). https://arxiv.org/pdf/2309.07014
8. RoboSense Airy (single/dual return point rates). https://wiki.openelab.io/robosense/robosense-airy · https://www.robosense.ai/en/rslidar/Airy
9. VERN: vegetation-aware robot navigation in dense unstructured outdoor environments. https://arxiv.org/pdf/2303.14502
10. Learning-on-the-Drive (ALTER): self-supervised adaptation of visual offroad traversability models. https://arxiv.org/pdf/2306.15226
11. WayFASTER: self-supervised traversability prediction. https://arxiv.org/pdf/2402.00683
12. Wild Visual Navigation. https://ora.ox.ac.uk/objects/uuid:8378677b-4bc1-4055-87cf-43c96bd31a12/files/r1j92g9257
13. Terrain traversability in forest applications, review (2025). https://www.researchgate.net/publication/389659060_On_terrain_traversability_analysis_in_unstructured_environments_recent_advances_in_forest_applications
