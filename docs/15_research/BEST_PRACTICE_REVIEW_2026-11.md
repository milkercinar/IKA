# En İyi Uygulama Taraması — Kasım 2026

Status: **Araştırma; karar değildir.** Buradaki her öneri uygulanmadan önce ilgili ADR, contract/config, test ve deney kaydıyla ayrı ayrı onaylanır. Sözleşme sürümleri (ROS 1.4.0, MQTT 1.1.0, payload 1.0.0) bu belgeyle değişmez.

- Tarih: 2026-11-21
- İsteyen: Oğuzhan Elmas ("Bu projede en büyük önceliğimiz her şeyi en iyi şekilde yapmak ... araştırmayı önceki şeyler ve beni ilgilendiren gelecekteki şeyler için koy")
- Hazırlayan: ekip; kaynak tarama + depodaki mevcut durum ve deney kayıtları
- Kaynak kalitesi işareti: **[resmi]** proje/standart belgesi, **[makale]** hakemli ya da arXiv, **[topluluk]** forum/blog/tek yazar. Topluluk bulguları yalnız yön gösterir; sayılar bizim ölçümümüz değildir.

## 0. Özet — en yüksek etkili 8 öneri

| # | Öneri | Neden | MVP | Öncelik |
| --- | --- | --- | --- | --- |
| 1 | `completed` tanımını kanonik belgeye hizala: ulaşılabilir serbest zemin tükenince `completed`; engelin kapladığı zemin ayrıca raporlanır | Şu an alanda tek bir taş varsa sonuç hep `partial`; [AREA_SURVEY_AND_HAZARD_ROUTING](../05_autonomy/AREA_SURVEY_AND_HAZARD_ROUTING.md) "completed = planner exhausted all reachable cells" diyor | R13 | Hemen (ADR) |
| 2 | Şerit sonrası **boşluk kapatma turu** (BA* tarzı geri dönüş): kanıt ızgarasındaki bilinmeyen ulaşılabilir kümelere hedefli kısa geçişler | Literatürde tam kapsamanın standart yolu; bizim %42.6'nın ana nedeni engel çevresi boşlukları | R13 | Hemen |
| 3 | Engele bakan uçta **taranmış şerit boyunca geri çekilme** (Nav2 BackUp, yalnız `scanned_no_indication` zeminde) | Kanonik madde 3 buna izin veriyor; uçta tam dönüş çemberi şartını kaldırır, boşluğu daraltır | R13 | Hemen |
| 4 | Şerit hedefleri için **ayrı, sıkı goal checker** (Nav2 çoklu goal checker) | 0.3 m genel tolerans engel önünde ön modülü ölümcül hücreye soktu (EXP_SURVEY_002) | R13/R8 | Hemen |
| 5 | **MPPI (DiffDrive) vs RPP** deneyi (EXP_NAV_002) + paletliye uygun kurtarma BT'si | MPPI geri gidebilir, engel yakınında daha yumuşak; RPP yerinde dönüşe dayanıyor | R8/R13 | Kısa vade |
| 6 | Bilinen engeller için **Boustrophedon hücre ayrıştırma** (kendi raster uygulamamız; Fields2Cover v2 referans/kıyas) | Engel etrafında daha az dönüş ve daha az boşluk; opennav_coverage engelli alanı henüz tam desteklemiyor | R13→R14 | Kısa vade |
| 7 | **Platform yol haritası ADR'si**: Gazebo Fortress EOL (Eylül 2026) geçti, Humble EOL Mayıs 2027 | Uzun ömürlü çalışma için Jazzy/Harmonic ya da Lyrical/Jetty; Jetson JetPack 6 = Ubuntu 22.04 kısıtı | Platform | 31 Aralık sonrası |
| 8 | **Tekrarlı deney** ve senaryo tabanlı test (ör. `scenario_execution`) | Tek koşuluk kanıtlarımız zayıf; R12 hata senaryoları için hazır çerçeve var | R12 | Orta vade |

## 1. Platform: ROS 2 / Gazebo sürümleri

**Durum:** Freeze v0.1 Humble + Jammy + Gazebo Fortress + CycloneDDS.

**Bulgu:**
- ROS 2 Humble EOL **Mayıs 2027**, Jazzy LTS **Mayıs 2029**, Lyrical Luth LTS (Mayıs 2026) **Mayıs 2031**. [resmi] [ROS releases](https://docs.ros.org/en/humble/Releases.html), [endoflife.date](https://endoflife.date/ros-2), [Lyrical duyurusu](https://discourse.openrobotics.org/t/ros-2-lyrical-luth-released/55021)
- Gazebo Fortress EOL **Eylül 2026** (geçti). Harmonic LTS (Jazzy'nin önerilen eşi), Jetty LTS Eylül 2025 – Mayıs 2031 (Lyrical eşi). [resmi] [ros_gz uyumluluk tablosu](https://github.com/gazebosim/ros_gz), [Gazebo kurulum](https://gazebosim.org/docs/all/ros_installation); Fortress tarihi için [topluluk] [CPS Gazebo notu](https://cps-gazebo-sim.readthedocs.io/en/latest/quick_info/software_dependencies_and_versions.html)
- Humble + Harmonic resmi olmayan OSRF paketleriyle mümkün (`ros-humble-ros-gzharmonic`); resmi Fortress paketleriyle çakışır. [resmi] [Gazebo ROS kurulumu](https://gazebosim.org/docs/all/ros_installation)
- Lyrical'da Nav2 binary'leri çıkışta hazır değildi (Mayıs 2026). [topluluk] [hbrobotics](https://groups.google.com/g/hbrobotics/c/2deMxwvw4Is)
- Jetson: JetPack 6.x Ubuntu 22.04 tabanlı (Humble yerel); JetPack 7 / Isaac ROS 4 AGX Orin desteği 2026 ortasında belirsizdi. [resmi] [Isaac ROS](https://nvidia-isaac-ros.github.io/repositories_and_packages/isaac_ros_mapping_and_localization/index.html), [topluluk] [NVIDIA forum](https://forums.developer.nvidia.com/c/robotics-edge-computing/isaac/67)

**Öneri:** 31 Aralık yazılım kabulüne kadar platform değişmez (risk). Ocak'ta "Platform v0.2" ADR'si: (a) Humble + Harmonic ara adımı, (b) Jazzy + Harmonic (Docker'da Jetson), (c) Lyrical + Jetty; karar ölçütleri Nav2/GLIM/rslidar/Isaac ROS binary durumu ve Jetson JetPack sürümü. GLIM, Nav2 ve kendi paketlerimiz için geçiş denemesi ayrı branch'te.

## 2. Alan taraması (R13) — en büyük açık

**Durum (EXP_SURVEY_001/002):** Kendi boustrophedon şeritlerimiz + engel farkındalıklı parça bölme + takılma sınırı. Engelli 4 × 4 m alan kilitlenmeden 270 s'de bitiyor ama `partial`, geçerli/ulaşılabilir %42.6.

**Bulgular:**
- **opennav_coverage** (Nav2 kapsama sunucusu, Apache-2.0): Humble'da yalnız Coverage Server (`ComputeCoveragePath`) çalışır; Navigator Iron+. Alan içi boşluklar (`voids`) ve içbükey alanlar README'de **hâlâ yapılacaklar listesinde**; GML ya da poligon girdisi; parametreler: `robot_width`, `operation_width`, `min_turning_radius`, headland, swath açısı (brute force), rota (boustrophedon/snake/spiral), yol (Dubins/Reeds-Shepp). Çıktı `nav_msgs/Path` + swath/dönüş bileşenleri. [resmi] [opennav_coverage](https://github.com/open-navigation/opennav_coverage), [Nav2 duyurusu](https://discourse.openrobotics.org/t/nav2-new-complete-coverage-planning-capabilities/34625)
- **Fields2Cover** (BSD-3, v2.1.x): v2 engelli ve içbükey alanları **trapezoidal/boustrophedon ayrıştırma** ile destekler; headland, OR-tools rota optimizasyonu, Dubins/Reeds-Shepp dönüşleri. Uyarı: ayrıştırma headland halkalarının bağlantısını bozabilir. [resmi] [Fields2Cover](https://fields2cover.github.io/), [GitHub](https://github.com/Fields2Cover/Fields2Cover), [makale] [Mier vd. RA-L 2023](https://www.arxiv.org/pdf/2210.07838)
- **BA\*** ve türevleri: ileri-geri süpürme, yakında kapsanmamış hücre kalmayınca A\* ile en yakın geri dönüş noktasına gidip devam; B-Theta\* sınır takibi ekler; online yeniden planlamada açgözlü sapmanın gereksiz dolaşma ürettiği, OARP-Replan'ın az kayıpla verimli olduğu raporlanıyor. [makale] [Springer B-Theta*](https://link.springer.com/10.1007/s10846-017-0485-x), [Ramesh vd. 2311.17837](https://arxiv.org/html/2311.17837v2), [CAP 2503.00647](https://arxiv.org/html/2503.00647v1), [C* 2505.13782](https://arxiv.org/pdf/2505.13782v1.pdf), [HDCP (Dubins)](https://par.nsf.gov/servlets/purl/10181223)
- **Kendi kanonik belgemiz:** pivot/geri gitme yalnız süpürülen yol zaten geçerli taranmışsa serbest (madde 3); `completed` = ulaşılabilir hücreler tükendi.

**Fark:** (1) Tamamlanma kuralımız (`unreachable == 0`) belgeden katı; (2) şerit sonrası boşluk kapatma yok; (3) engele bakan uçta geri çekilme yok, bu yüzden 1.52 m dönüş payı; (4) Nav2 genel goal toleransı (0.3 m) şerit hassasiyeti için gevşek.

**Öneri (sırayla, her biri ölçülü):**
1. ADR: `completed` = ulaşılabilir serbest hücrelerde bilinmeyen ≤ eşik ve kapatılamayan boşluk kalmadı; ölümcül traversability'nin kapladığı hücreler `unreachable` olarak raporlanır ve tek başına `partial` yapmaz. Rota yokluğu (kanonik madde 7) hâlâ `partial`. Sözleşme alanları yeter (`unreachable_area_m2`, `completion_code`, detay); yeni alan gerekirse ayrı ADR.
2. Boşluk kapatma turu: şeritlerden sonra kanıt ızgarasında bilinmeyen ve ulaşılabilir (ölümcüle ayak izi+pay uzaklıkta) hücrelerin 4-bağlı kümeleri; her küme için dedektörü üzerine getiren poz(lar), en yakın sıradan; başarısız küme `unreachable`. Döngü yeni küme kalmayınca biter (BA\* geri dönüş fikri).
3. Engele bakan parça sonunda, ayak izinin süpüreceği zemin `scanned_no_indication` ise Nav2 BackUp ile geri çekil, sonra dön; uç payı dönüş çemberi yerine ayak izi + pay + hassas tolerans olur.
4. Şerit hedefleri için ayrı `precise_goal_checker` (ör. 0.1 m) — Nav2 FollowPath'te goal checker seçimi; genel navigasyon 0.3 m kalır.
5. Bilinen engellerde Boustrophedon hücre ayrıştırma (raster üzerinde kendi uygulamamız; bağımlılık eklemeden). Fields2Cover v2'yi kıyas/doğrulama aracı olarak deneyelim (C++/Python, BSD-3); opennav_coverage voids desteği tamamlanınca yeniden değerlendirilir.
6. Kabul: EXP_SURVEY_003'te birden çok engel dağılımı × en az 3 tekrar; hedef "engelli alanda `completed` + engel bandı dışında bilinmeyen ≤ %2".

## 3. Navigasyon ve güvenlik zinciri (R7/R8)

**Durum:** NavFn + RPP; Humble Collision Monitor yalnız yavaşlatma (stop/approach ölçüldü, uygun değil); son kapı `rover_vehicle` (ön kapı + harita kapısı).

**Bulgular:**
- MPPI: DiffDrive modeli (paletli için olağan yaklaşım), eklenti kritikler, 4. nesil i5'te 50+ Hz; kıyas çalışmasında RPP görev süresinde, MPPI kontrol eforunda en iyi. Paletliye özgü kayma modeli yok, ampirik ayar gerekir. [resmi] [MPPI](https://docs.nav2.org/configuration/packages/configuring-mppic.html), [makale] [RPP](https://arxiv.org/pdf/2305.20026), [topluluk] [Vector Pursuit (skid-steer)](https://medium.com/black-coffee-robotics/vector-pursuit-controller-plugin-for-ros2-navigation-07cd02d1bbb8)
- Smac 2D: maliyet farkındalıklı A\*, `cost_travel_multiplier` yolu koridor ortasına iter (diferansiyel/paletli için uygun; Hybrid-A\* araba benzeri araçlar için). [resmi] [Smac 2D](https://docs.nav2.org/configuration/packages/smac/configuring-smac-2d.html), [makale] [Macenski vd.](https://arxiv.org/pdf/2307.15236)
- Collision Monitor: Jazzy+ belgelerinde hız poligonları, kaynak başına zaman aşımı ve `processApproach`; Humble ile farkları tam belgelenmemiş. [resmi] [Collision Monitor](https://docs.nav2.org/configuration/packages/configuring-collision-monitor.html)

**Öneri:** EXP_NAV_002: aynı senaryolarda RPP vs MPPI (geri gitmeye izinli) vs Smac 2D + RPP; ölçüt: engel yakını takılma sayısı, minimum açıklık, süre, kontrol eforu; ≥ 3 tekrar. Kurtarma BT'si: spin yerine "bilinen boş zeminde geri çekil → yeniden planla"; harita kapısıyla tutarlı. Platform geçişinde Collision Monitor approach/stop yeniden ölçülür; o zamana kadar ön kapı kalır.

## 4. 3B haritalama ve konumlama (R6, görev başına harita)

**Durum:** GLIM + `lio_map_bridge` (`map -> odom`) + kendi 2D/2.5D projeksiyonumuz.

**Bulgular:**
- GLIM: GPU destekli, doğrulukta güçlü; çoklu oturum birleştirme demosu var; yerleşik yeniden konumlama API'si bulunamadı. [resmi] [GLIM](https://koide3.github.io/glim), [makale] [GLIM 2407.10344](https://www.arxiv.org/pdf/2407.10344)
- Mid-360 topluluk kıyasında APE RMSE: GLIM 0.040, DLIO 0.096, FAST-LIO2 0.112, KISS-ICP 0.123 m (kapalı alan, döngü kapama etkisi; tek yazar). [topluluk] [Discourse kıyası](https://discourse.openrobotics.org/t/slam-benchmark-on-livox-mid-360-public-dataset-our-own-uav-flight-data-kiss-icp-dlio-fast-lio2-glim/57912)
- Haritalı konumlama: `lidar_localization_ros2` (global relocalization üretim seviyesinde değil), slam_toolbox poz grafiği kaydet/yükle (2D). [topluluk] [lidar_localization_ros2](https://docsearch.algolia.com/mcp/docs/repo/rsasaki0109/lidar_localization_ros2), [resmi] [slam_toolbox](https://index.ros.org/r/slam_toolbox/)
- Traversability: elevation mapping (grid_map) + adım/eğim/pürüzlülük filtreleri standart; `elevation_mapping_cupy` çoğunlukla ROS 1; Jazzy için açık kaynak deneyime dayalı yaklaşım var. [makale] [elevation_mapping_cupy](https://arxiv.org/pdf/2204.12876), [resmi] [traversability_estimation](https://github.com/leggedrobotics/traversability_estimation), [makale] [2507.00882](https://arxiv.org/pdf/2507.00882)

**Öneri:** GLIM kalsın (en güçlü aday, R6 kararıyla tutarlı). Görev başına harita kaydet/geri yükle için: GLIM harita dökümü + kendi `small_gicp` tabanlı yeniden konumlama düğümü (aynı yazar ekosistemi) — ayrı ADR ve deney. Traversability projeksiyonuna eğim/adım/pürüzlülük katmanları grid_map kurallarıyla; Jetson'da nvblox (LiDAR destekli) değerlendirmesi H hattında.

## 5. Gateway ve MQTT (R9)

**Durum:** Komutlar retain'siz, şema + `rover_id` + `message_id` tekrar denetimi, uygulama seviyesinde `mission/status`.

**Bulgular:** Broker PUBACK robot onayı değildir; uygulama seviyesinde yanıt şart; retain yalnız durum/LWT için; QoS 1'de tekrar gelir (idempotent/tekrar denetimi); kalıcı oturumda kuyruktaki bayat komut tehlikelidir → süre aşımı/sıra; MQTT 5 Response Topic + Correlation Data istek/yanıt eşlemesi. [topluluk] [Zebra QoS](https://techdocs.zebra.com/dcs/rfid/rfd40-90-mqtt/api-reference/mqtt/protocol-reference/qos-and-delivery-semantics/), [NATS MQTT](https://docs.nats.io/learn/mqtt/qos-sessions-and-retained)

**Öneri:** Mevcut tasarım bu ilkelerin çoğunu karşılıyor. Eksik olabilecekler (R9'da kontrol): komutlarda üretim zamanı + en çok yaş (bayat komut reddi), retained LWT "offline" durumu, MQTT 5 message expiry. Her biri MQTT 1.x ADR'si gerektirir.

## 6. 3B harita aktarımı (T5) ve ağ

**Bulgular:** `point_cloud_transport` + Draco (Humble'da paket var) kayıplı sıkıştırma; `rmw_zenoh` Humble binary'leri var ama bütün düğümler aynı RMW'yi kullanmalı. [resmi] [point_cloud_transport](https://index.ros.org/r/point_cloud_transport/), [draco_point_cloud_transport](https://index.ros.org/p/draco_point_cloud_transport/), [rmw_zenoh](https://discourse.ros.org/t/rmw-zenoh-binaries-for-rolling-jazzy-and-humble/41395)

**Öneri:** Kontrol/telemetri MQTT'de kalır; harita parçaları ayrı kanal: sürümlü, checksum'lı, devam ettirilebilir parçalar (T5 ADR), Draco ile sıkıştırma ve `EXP_GCS` bant genişliği ölçümü. RMW değişikliği yalnız platform ADR'siyle.

## 7. Ön RGB–LiDAR renkli bulut (R15)

**Bulgular:** `direct_visual_lidar_calibration` (koide3): hedefsiz, tek çekimle, NID tabanlı ince ayar, ROS 1/2, Humble Docker imajı; otomatik ilk tahmin SuperGlue kullanır (ticari kullanım yasak; akademik kullanımda dikkat, elle ilk tahmin seçeneği var). [makale] [2302.05094](https://arxiv.org/pdf/2302.05094.pdf), [resmi] [belgeler](https://koide3.github.io/direct_visual_lidar_calibration)

**Öneri:** İlker/Baran'ın I6 işiyle hizalı: kalibrasyon bu araçla (elle ilk tahmin), renklendirme düğümü + `EXP_FUSION_001` metrikleri. Mevcut [RGB_LIDAR_FUSION_ADVANCED.md](RGB_LIDAR_FUSION_ADVANCED.md) ile birlikte okunmalı.

## 8. GNSS / RTK / heading (T4, UM982)

**Bulgular:** UM982 tek modül + çift anten ile hareketli baz heading; Unicore'a özel NMEA cümleleri (heading çıkışı varsayılan kapalı, `UNIHEADINGA` ile açılır); RTCM3 düzeltmeleriyle RTK float/fixed. Hazır ROS 2 sürücüsü bulunamadı. robot_localization çift EKF + `navsat_transform`; Nav2'nin resmi GPS ile navigasyon öğreticisi var (Humble dalında farklılıklar raporlanmış). [resmi] [PX4 UM982](https://docs.px4.io/main/en/gps_compass/rtk_gps_holybro_unicore_um982.html), [navsat_transform](https://docs.ros.org/en/rolling/p/robot_localization/navsat_transform_node.html), [Nav2 GPS](https://docs.nav2.org/tutorials/docs/navigation2_with_gps.html), [topluluk] [Humble GPS WPF](https://yiyuanlinxx.github.io/posts/2025/01/nav2-gps-wpf-humble)

**Öneri:** T4'te küçük bir Unicore ayrıştırıcı (NMEA + UNIHEADINGA → `NavSatFix` + heading) ve heading'in kalitesine göre (RTK fixed/float) robot_localization'a koşullu füzyon; WGS84 tarama ancak georeference kalite kapısı geçince (kanonik kural).

## 9. LiDAR (Airy 96 aday, T1)

**Bulgular:** Airy: 360° × 90° yarımküre görüş, 60 m. `rslidar_sdk` BSD; Airy'nin `lidar_type` desteği ve ışın sayısı bu taramada doğrulanamadı. [resmi] [RoboSense Airy](https://www.robosense.ai/en/rslidar/Airy), [rslidar_sdk](https://index.ros.org/p/rslidar_sdk/)

**Öneri:** Donanım kararından önce `rslidar_sdk` kaynak kodunda Airy desteği ve datasheet revizyonu kontrol edilir (T1); ışın sayısı yalnız datasheet ile kayda girer.

## 10. Simülasyon sadakati ve test

**Bulgular:** gz-sim'de `TrackedVehicle` sistemi var (örnek dünya `tracked_vehicle_simple.sdf`); paletli kayma için resmi ayar rehberi bulunamadı. `scenario_execution` (Intel Labs, OpenSCENARIO 2 DSL + py_trees) ROS 2/Nav2/Gazebo eylem kütüphaneleriyle tekrarlanabilir senaryo testleri sağlar. [resmi] [TrackedVehicle](https://gazebosim.org/api/sim/9/classgz_1_1sim_1_1systems_1_1TrackedVehicle.html), [makale] [scenario_execution 2409.07080](https://arxiv.org/pdf/2409.07080), [resmi] [scenario_execution](https://index.ros.org/r/scenario_execution/)

**Öneri:** R12 hata senaryoları (dedektör/konum/ağ arızası) için `scenario_execution` değerlendirmesi; her deney ≥ 3 tekrar ve ortalama/en kötü değer; fiziksel öncesi palet kayma parametreleri ölçümle.

## 11. Mayın farkındalıklı tarama alanı (tüm survey işleri)

**Bulgular:** Tespit insani mayın temizliğinde darboğaz; robotik tespit olgun değil (GPR dizileri TRL ~4 → 6-7 beklentisi, 2012); çok sensörlü (metal dedektör + GPR + termal) yaklaşımlar; modelden gelen ≥ %95 duyarlılık iddiaları doğrulanmamış. [makale] [Gryphon](https://journals.sagepub.com/doi/10.5772/5699), [TIRAMISU](https://mecatron.rma.ac.be/pub/2012/RISE-TIRAMISU.pdf), [MDPI 2024](https://www.mdpi.com/2673-4591/104/1/63/html)

**Öneri:** Terminolojimiz (`scanned_no_indication` ≠ güvenli) literatürle uyumlu; korunmalı. Dedektör seçilince swath/hız/yükseklik politika değerleri datasheet + ölçümle `survey-policy-v0.2`'ye taşınır. IMAS 07.11 / 08.20 referansları ([MINE_AWARE_AREA_SURVEY](../00_overview/MINE_AWARE_AREA_SURVEY.md)) roverın alan serbest bırakma kararı vermediği ilkesini destekler.

## 12. Bu araştırmanın açık kalanları

- Nav2 Coverage Server yapılandırma sayfası (404) ve Fields2Cover API alt sayfaları okunamadı; F2C engel ayrıştırma ayrıntısı kaynak kodu/deneme ile doğrulanmalı.
- GLIM harita kaydet/yükle biçimi ve yeniden konumlama API'si doğrulanmadı.
- Airy'nin `rslidar_sdk` desteği ve ışın sayısı doğrulanmadı.
- Topluluk kaynaklı sayılar (SLAM kıyası, MQTT bant genişliği) bizim ölçümümüz değildir.
