# TURAN Sabit Sensör ve GNSS Tasarım Yönü

Durum: 2026-11-04 aday ürün + kararlaştırılmış yerleşim hedefi. Bu belge bir satın alma, CAD ölçüsü, kalibrasyon veya fiziksel kabul kaydı değildir. Envanter ve BOM durumlarını [CURRENT_HARDWARE_STATE.md](CURRENT_HARDWARE_STATE.md) ile [bom.yaml](../../config/hardware/bom.yaml) belirler. Mekanik kaynak Ahmet'in revizyonlu CAD'i, sim kaynak `rover_description` ve `rover_simulation` paketleridir.

## Tek ana LiDAR: RoboSense Airy 96 adayı

Airy 96, 360° yatay × 90° düşey yarımküresel FoV sunan ana ürün adayıdır ([RoboSense ürün kılavuzu](https://robosense-robotics.github.io/product-manual/en/Airy/)). Önceki Fairy 48 ve Unitree L2 araştırmaları karar geçmişinde kalır; yeni ana tasarımda iki pahalı LiDAR şartı yoktur. Model seçimi/tedarik/uygunluk henüz onaylı BOM değildir.

**Yerleşim kararı:** dome/optik yarımküre yukarı bakacak dik montaj yerine yaklaşık 90° yatırılmış, yarımküre ekseni aracın ileri `+X` yönüne bakan yerleşim hedeflenir. LiDAR ana şasiye bağlı kısa, rijit, üst-ön taşıyıcıda durur; çıkarılabilir ön görev modülünden bağımsızdır. Kamera datumları aynı rijit yapıda bulunur. Tam açı/konum, üretici montaj/termal/koruma koşulları, konektör erişimi ve Ahmet'in gerçek CAD görüş analizi sonrası freeze edilir. Konsept görsel CAD/ışın izi veya üretici onayı değildir.

FoV ifadesi aracın çevresinde anlık 360° görüş iddiası değildir. Yarımküre öne döndüğünde arka yarımküre anlık kör kalır; şasi, modül, anten ve kamera braketi ek kör alan yaratabilir. Minimum mesafe, ön zemin nokta yoğunluğu, rampa/çukur görünürlüğü, dönüş ve geri sürüşte tazelik deneyle ölçülür. Görülmeyen alan traversable/safe ilan edilmez. 2026-11-04 sim keşfi ([EXP_SLAM_003](../../workspaces/rover_core/experiments/EXP_SLAM_003.md)): bu montajda zemin noktaları LiDAR odometrisinde yerinde dönüşü bastırdı; zemin bandı eşleştirmeden çıkarılınca sorun kalktı. Açık düz alanda LiDAR odometrisinin yapı eksikliği fiziksel testte ayrıca ölçülmelidir. Geçmiş taramalardan biriken 3B harita anlık engel gözlemi yerine geçmez. Yakın arka/yan algılama ihtiyacı kanıtlanırsa uygun ek sensör adayları ayrı ADR/BOM ile değerlendirilir.

LiDAR'ın kendi IMU veri akışı üretici kılavuzunda tanımlıdır; bunun `imu_link` için kullanılabilirliği zaman damgası, covariance, eksen, montaj ve hata davranışı doğrulanmadan kabul edilmez. Mevcut L1 sim IMU ayrı ve simulation-only'dir. Mevcut ROS `/sensors/lidar/points` ve `/sensors/imu/data` sözleşmeleri ad değiştirmez.

## RGB kameralar ve renklendirme

Ürün hedefi çoklu RGB görüş ve ileride 360° panoramik operatör deneyimidir (2026-11-28: LiDAR'ın yarım küresini kapsayan çoklu kamera renklendirme tasarımı ve sırası [HEMISPHERE_RGB_COLORIZATION.md](../15_research/HEMISPHERE_RGB_COLORIZATION.md), Rover Core R17). 3-4 ön kamera, ön-alt/ön-üst ile yan/arka görüş tasarım seçenekleridir, kesin sayı/ürün/lens/ROS frame değildir. Bugünkü aktif sözleşme tek ön RGB kamera ve `/perception/lidar/colorized_points` minimum core çıktısıdır; çoklu kamera için yeni topic/frame ve kalibrasyon matrisi ancak ADR ile açılır.

Renkli bulut için her kamera intrinsic, LiDAR-kamera extrinsic, ortak zaman ve görünürlük/örtülme testi gerekir. Jetson hedef işlem yeridir; çoklu kamera kaynak tüketimi ölçülmeden sayı dondurulmaz. Kameranın görmediği nokta renksiz kalır; yanlış kameradan renk atanmaz. SLAM, obstacle avoidance ve güvenli sürüş renkli bulut üretimine bağımlı değildir. Ham video MQTT'ye girmez.

## İki onboard GNSS anteni ve RTK düzeltmesi

Holybro H-RTK Unicore UM982 çift antenli alıcı mevcut adaydır; [Holybro ürün sayfası](https://holybro.com/products/h-rtk-unicore-um982) çift onboard antenle moving-baseline heading'i, dış düzeltme ile RTK konumlandırmayı ayrı yetenekler olarak tanımlar. İki anten, aracın ön ve arka üstünde uzunlamasına merkez eksenine yakın, rijit ana şasiye bağlı, açık gökyüzü görüşlü ve baseline'ı ölçülmüş olarak planlanır. Antenler modüle takılmaz. Konsept çizimdeki `~1.0 m` gerçek ölçü değildir. Ahmet tasarım/ölçüm; Nisa koaksiyel/EMI/RF/enerji; Oğuzhan sürücü, timestamp, frame ve füzyon kanıtını devreder.

Onboard ön/arka antenler base + rover çifti değildir. Santimetre sınıfı RTK düzeltmesi için ayrı istasyon veya kabul edilmiş düzeltme kaynağı/bağlantısı gerekir; bunun modeli, bulunurluğu ve protokolü TBD. Heading kalite ve RTK FIX kalite durumları ayrı gösterilir. FIX kaybında local odometry/SLAM durumuna göre belirsizlik artışı gösterilir; WGS84 konumu kesinmiş gibi kullanılmaz. `map` x/y metre ile WGS84 lat/lon derece dönüştürmesi kanıtlı georeference olmadan yapılmaz.

Aktif TF ağacında yalnız `gnss_link` bulunur. Önerilen `gnss_front`/`gnss_rear` ve ilave kamera frame'leri aktif değildir; exact alıcı/anten topolojisi ve ölçümlü dönüşümlerle ADR gerektiğinde ele alınır. `map -> odom` ve `odom -> base_link` tek yayıncı kuralı sürer.

## Kanıt kapıları

1. RoboSense/Holybro datasheet ve exact model/revision ile aday karşılaştırması; üretici montaj, güç, zaman, protokol ve sürücü uyumu.
2. Ahmet CAD: FoV/ray trace, modül kaynaklı occlusion, ön zemin yoğunluğu, GNSS sky view, mast titreşimi, servis ve as-built datum.
3. Nisa: gerçek güç/koruma, koaksiyel ve veri kablosu rotası, EMI ve konektör değerlendirmesi.
4. Oğuzhan: sim parametre kaynağı, Gazebo FoV/kör alan, REP-103 transform, timestamp/kalibrasyon, SLAM/Nav2/freshness testleri.
5. Ancak receipt ve bench ölçümü sonrası fiziksel adapter/kalibrasyon kabulü. 2026-11-04'ten beri Gazebo LiDAR Airy 96 aday datasheet profilidir (`config/simulation/sensor_models.yaml`, öne yatay varsayımsal montaj); seçilmiş/kalibre edilmiş cihaz değildir ve Airy 96 simülasyonu olarak etiketlenmez.
