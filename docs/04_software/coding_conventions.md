# Coding Conventions

Status: Draft

## Genel

- Interface değişiklikleri dokümantasyonsuz yapılmamalıdır.
- Simülasyon ve gerçek donanım ayrımı açık tutulmalıdır.
- Fake data, Gazebo ve gerçek rover aynı mesaj sözleşmesine mümkün olduğunca uymalıdır.
- Magic number kullanılmamalı; değerler config dosyalarında tutulmalıdır.

## ROS2

- Node sorumlulukları küçük ve açık olmalıdır.
- Topic isimleri merkezi interface dokümanına uygun olmalıdır.
- Frame isimleri tutarlı olmalıdır.
- Diagnostics ve logging ihmal edilmemelidir.

## Ground Station

- Backend dış dünya ile rover arasındaki sınırı net tutmalıdır.
- UI doğrudan MQTT karmaşıklığına maruz kalmamalıdır.
- WebSocket canlı veri için kullanılmalıdır.
- Görev ve telemetri JSON şemaları version'lanmalıdır.

## AI

- Model versiyonu, dataset versiyonu ve inference config kayıt altına alınmalıdır.
- Jetson optimizasyonları ölçümle doğrulanmalıdır.
- ROS2 output formatları sabitlenmeden UI entegrasyonu yapılmamalıdır.

