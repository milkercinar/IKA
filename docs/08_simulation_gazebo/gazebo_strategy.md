# Gazebo Strategy

Gazebo projenin ortak simülasyon ve test ortamıdır.

## Neden Gazebo?

- Gerçek donanım gelmeden geliştirme yapılabilir.
- Ground Station test edilebilir.
- Otonomi algoritmaları kontrollü ortamda denenebilir.
- AI pipeline sanal kamera veya replay ile test edilebilir.
- Ekip ortak bir digital twin üzerinde çalışabilir.

## Geliştirme Sırası

```text
Fake data -> Gazebo -> recorded/bench test -> gerçek rover
```

## Kritik Prensip

Gazebo Rover ve Physical Rover aynı canonical ROS 2 topic/frame/type contract'ını sağlamak ZORUNDADIR. Ground Station tarafında Fake/Gazebo/Physical provider'lar aynı MQTT/schema contract'ını verir; yalnız adapter/provider implementation değişir.

## Çalışma Modeli

- Günlük geliştirme kişisel ROS/Gazebo profiliyle yapılır.
- Ortak entegrasyon profili yalnızca planlı uçtan uca testte açılır.
- Simülasyon zamanı kullanan bütün ROS2 node'larında `use_sim_time` etkin olmalıdır.
- Tek oturumda tek `/clock` kaynağı bulunmalıdır.
- Sensör plugin'i ile gerçek sensör sürücüsü aynı üst seviye topic/frame sözleşmesini sağlamalıdır.
- Kişisel simülasyon verisi ayrı rover kimliğiyle MQTT'ye çıkarılmalıdır.

Uygulama ayrıntıları [setup_and_usage.md](setup_and_usage.md) ve [multi_user_profiles.md](multi_user_profiles.md) içindedir.
