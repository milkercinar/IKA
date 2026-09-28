# Project Status

Son güncelleme: 2026-09-28

## Genel Durum

Proje şu anda kapsam, mimari, görev paylaşımı, simülasyon stratejisi ve AI-context dokümantasyonu oluşturma aşamasındadır.

Kod tabanı henüz oluşturulmadı. Bu klasörün mevcut amacı; ekip üyeleri ve AI araçları için proje hafızasını, mimari kararları, interface sözleşmelerini ve görev alanlarını düzenli tutmaktır.

## Tamamlananlar

- Ana proje vizyonu netleşti: modüler otonom keşif ve görev roverı.
- Çekirdek ekip rolleri ilk seviyede tanımlandı.
- Gazebo ortak simülasyon/test ortamı olarak belirlendi.
- ROS2 rover iç dili, MQTT/API rover dış dünya dili olarak konumlandırıldı.
- Ground Station kapsamı tanımlandı.
- AI/perception tarafında İlker + Baran sorumluluğu netleşti.
- Drone Dock ikinci dönem modülü olarak konumlandırıldı.
- Teknik bölüm bazlı çalışma alanları (`rover_core`, `ai_perception`, `ground_station`) ve AI ilerleme kayıt protokolü oluşturuldu.
- Paralel Gazebo kullanımı için ROS domain, Gazebo partition ve rover kimliği profilleri tanımlandı.
- Donanım gelene kadar izlenecek sanal geliştirme aşamaları dokümante edildi.
- Private GitHub repository `oguzhanelmas0/IKA` oluşturuldu; default branch `main` ve GitHub hesabıyla eşleşen repository-local commit kimliği yapılandırıldı.

## Sıradaki Teknik İşler

1. Rover communication interface v1'i ekipçe gözden geçir.
2. Ubuntu + ROS2 + Gazebo uyumluluk matrisini kesinleştir.
3. Gazebo digital twin için minimum sensör ve robot model kapsamını kesinleştir.
4. Kişisel runtime profillerini gerçek launch/config dosyalarına dönüştür.
5. Ground Station fake data contract'ını JSON örnekleriyle sabitle.
6. ROS2 node/topic taslağını çıkar.
7. Donanım eksik listesini satın alma önceliğine göre sırala.
8. Elektrik/elektronik sorumluluğunu netleştir.
9. İlk dönem MVP kapsamını dondur.

## Blockers / TBD

- GNSS/RTK modeli seçilmedi.
- Kamera modeli seçilmedi.
- 4G modem ve telemetri donanımı seçilmedi.
- Elektrik/elektronik sahipliği net değil.
- Operasyon ve yarışma/fon takip rolü net değil.
- Modül mekanik/güç/veri standardı kesinleşmedi.
- Veritabanı, harita ve video streaming tercihi kesinleşmedi.
- Ubuntu, ROS2 ve Gazebo sürümleri kesinleşmedi; bu nedenle kurulum komutlarındaki sürüm/paket adları şimdilik yer tutucudur.

## Yakın Dönem MVP

MVP şu yetenekleri hedeflemelidir:

- Gazebo üzerinde rover modeli.
- Fake/Gazebo telemetri.
- Ground Station harita ve waypoint gönderimi.
- ROS2 navigation goal akışı.
- Temel obstacle avoidance.
- Sanal kamera veya kayıtlı veriyle AI detection akışı.
- MQTT/WebSocket köprüsü.
