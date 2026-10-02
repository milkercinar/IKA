ARCHIVED ORIGINAL PATH: README.md
STATUS: PRE-ARCHITECTURE-FREEZE REFERENCE; NOT CANONICAL; DO NOT IMPLEMENT FROM THIS COPY.

/home/oguzhanelmas/.profile: line 29: /home/oguzhanelmas/snap/code/259/.local/share/../bin/env: No such file or directory
# İKA - Modüler Otonom Keşif ve Görev Roverı

Bu klasör, İKA projesinin insanlar ve AI araçları tarafından hızlıca anlaşılması için düzenlenmiş ana proje bilgi alanıdır.

## Proje Özeti

İKA, hazır paletli bir kara platformu üzerine kurulan modüler, otonom, keşif ve görev roverı projesidir. Sistem; ROS2 tabanlı otonomi, LiDAR/GNSS/IMU/encoder füzyonu, Gazebo simülasyonu, edge AI algılama ve 4G/telemetri üzerinden yer istasyonu bağlantısını bir araya getirir.

Ana vizyon:

```text
Base Platform -> Autonomy Core -> Intelligence Layer -> Mission Modules
```

Rover iç dili ROS2, rover ile dış dünya arasındaki haberleşme dili MQTT/API yaklaşımıdır. Video akışı için MQTT yerine WebRTC veya RTSP düşünülmektedir.

## İlk Okunacak Dosyalar

AI araçları ve yeni ekip üyeleri için önerilen okuma sırası:

1. [AI_CONTEXT.md](AI_CONTEXT.md)
2. [PROJECT_STATUS.md](PROJECT_STATUS.md)
3. [workspaces/README.md](workspaces/README.md)
4. İlgili teknik bölümün `workspaces/<alan>/STATUS.md` ve `ACTIVE_TASK.md` dosyaları.
5. [docs/01_team/team.md](docs/01_team/team.md)
6. [docs/10_interfaces_protocols/rover_communication_interface_v1.md](docs/10_interfaces_protocols/rover_communication_interface_v1.md)
7. [docs/13_roadmap/roadmap.md](docs/13_roadmap/roadmap.md)

AI coding agents için ayrıca:

- [AI_AGENT_GUIDE.md](AI_AGENT_GUIDE.md)
- [AI_INSTRUCTIONS_ALT.md](AI_INSTRUCTIONS_ALT.md)
- [AI_INSTRUCTIONS.md](AI_INSTRUCTIONS.md)
- [AI_INSTRUCTIONS_IDE.md](AI_INSTRUCTIONS_IDE.md)

## Güncel Aşama

Proje dokümantasyon, simülasyon mimarisi ve arayüz sözleşmeleri oluşturma aşamasındadır.

Öncelikli teknik akış:

```text
Fake data -> Gazebo -> recorded/bench test -> gerçek rover
```

Gerçek donanım geldiğinde yazılım arayüzleri korunmalı; simülasyonda çalışan görev, telemetri ve algılama akışları mümkün olduğunca aynı mesaj sözleşmeleriyle gerçek sisteme taşınmalıdır.

## Ana Klasörler

- `docs/`: İnsan-okunur ayrıntılı proje dokümantasyonu.
- `workspaces/`: Teknik bölüm bazlı çalışma, durum, iş günlüğü ve devir kayıtları.
- `interfaces/examples/`: Haberleşme ve veri şemaları için örnek JSON dosyaları.
- `docs/templates/`: Toplantı, deney, karar, test ve görev şablonları.
- `sources/`: Kullanıldığında dışarıdan gelen referans materyaller için ayrılmış isteğe bağlı alan. Kaynağı ve sahibi bilinmeyen dosyalar görev kapsamı açıkça gerektirmedikçe değiştirilmemelidir.

## Kritik Prensipler

- Kesinleşmeyen donanım, tarih, teknik değer ve ekip atamaları `TBD` olarak kalmalıdır.
- ROS2 topic, MQTT topic ve JSON şemaları değişirse [docs/10_interfaces_protocols/rover_communication_interface_v1.md](docs/10_interfaces_protocols/rover_communication_interface_v1.md) güncellenmelidir.
- Gazebo, Ground Station ve gerçek rover aynı görev/telemetri mantığına bağlanmalıdır.
- Modüller rover açısından `capability` olarak görülmelidir.
- Her AI göreve başlamadan önce sorumlu teknik bölümün `ACTIVE_TASK.md` dosyasını güncellemeli; her anlamlı ilerlemeden sonra `STATUS.md`, `WORKLOG.md` ve gerekiyorsa `HANDOFF.md` kayıtlarını tamamlamalıdır.
- Ortak bir dosyayı düzenlemeden önce diğer bölümlerin aktif görevlerinde aynı dosyanın sahiplenilmediği kontrol edilmelidir.

