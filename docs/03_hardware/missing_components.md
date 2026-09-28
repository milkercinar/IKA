# Missing Components

## Ana Eksikler

| Donanım | Öncelik | Not |
| --- | --- | --- |
| GNSS/RTK | Yüksek | Localization ve saha görevleri için kritik |
| RGB kamera | Yüksek | AI/perception için temel görüntü girdisi |
| 4G modem | Yüksek | Uzak bağlantı ve Ground Station için gerekli |
| Telemetri altyapısı | Yüksek | MQTT/API dış dünya bağlantısı için gerekli |
| NVMe SSD | Orta/Yüksek | Log, rosbag, dataset ve model dosyaları için |
| Stereo kamera | Opsiyonel/Sonraki aşama | Derinlik algısı için faydalı; ilk fazda zorunlu değil |

## Satın Alma Önceliği İçin Notlar

Önceliklendirme yapılırken şunlar dikkate alınmalıdır:

- ROS2 driver desteği.
- Jetson uyumluluğu.
- Dış mekan dayanımı.
- Güç tüketimi.
- Montaj kolaylığı.
- Yerel tedarik ve teslim süresi.
- Dokümantasyon kalitesi.

Kesin model seçimi yapılmadan teknik değer yazılmamalıdır.

