# Project Brief

## Kısa Tanım

İKA, modüler görev sistemleriyle genişletilebilen, ROS2 tabanlı, paletli, otonom keşif ve görev roverıdır.

Rover; zorlu arazide hareket edebilme, çevresini haritalama, hedef noktaya otonom gidebilme, sensör ve kamera verilerinden AI destekli çıkarımlar üretebilme, yer istasyonu ile uzaktan yönetilebilme ve ileride farklı görev modülleriyle farklı senaryolara uyarlanabilme hedefiyle tasarlanır.

## Ana Hedefler

- Otonom hareket.
- SLAM ve haritalama.
- Localization.
- GNSS/RTK + IMU + LiDAR + encoder entegrasyonu.
- Obstacle avoidance.
- Waypoint navigation.
- Görüntü analizi.
- Local/edge AI.
- 4G/telemetri ile yer istasyonu bağlantısı.
- Modüler görev altyapısı.

## Neden Modüler?

Tek bir ana rover gövdesi, farklı görev modülleriyle farklı kullanım alanlarına uyarlanabilir:

- Keşif.
- Haritalama.
- Kumsal temizliği.
- Drone destekli gözlem.
- Numune toplama.
- Zemin/anomali tarama.

Ana mesaj:

> Tek bir rover, farklı görevler için farklı modüller.

