# Coding Conventions

Status: Draft

## Genel

- Interface değişiklikleri dokümantasyonsuz yapılmamalıdır.
- Simülasyon ve gerçek donanım ayrımı açık tutulmalıdır.
- Fake Rover, Gazebo Rover ve Physical Rover aynı outward-facing logical contract'a uymak ZORUNDADIR; yalnızca provider/adapter uygulaması değişebilir.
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
