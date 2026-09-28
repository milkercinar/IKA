# AI Agent Guide

Bu dosya AI araçları ve benzeri coding agent araçları için kısa çalışma kılavuzudur.

## Önce Oku

Her görevde önce şu dosyaları kontrol et:

1. [AI_CONTEXT.md](AI_CONTEXT.md)
2. [PROJECT_STATUS.md](PROJECT_STATUS.md)
3. [workspaces/README.md](workspaces/README.md)
4. Görevin teknik bölümüne ait `workspaces/<alan>/STATUS.md`, `ACTIVE_TASK.md` ve `HANDOFF.md` dosyaları.
5. Diğer bölümlerin `ACTIVE_TASK.md` dosyaları; ortak dosya çakışması olup olmadığını kontrol etmek için.
6. [docs/10_interfaces_protocols/rover_communication_interface_v1.md](docs/10_interfaces_protocols/rover_communication_interface_v1.md)
7. Görevin alanına göre ilgili `docs/` klasörü.

## Zorunlu AI Çalışma Döngüsü

Her AI araçları veya benzeri AI oturumu aşağıdaki döngüyü uygulamalıdır:

1. Görevin hangi teknik bölüme ait olduğunu ve insan görev sahibini belirle.
2. İlgili `workspaces/<alan>/ACTIVE_TASK.md` dosyasında görevi `ACTIVE` yap; amaç, görev sahibi, planlanan dosyalar, mevcut adım ve AI aracını yaz.
3. Bütün `workspaces/*/ACTIVE_TASK.md` dosyalarını tara. Başka bir aktif görev aynı dosyayı veya aynı ortak bileşeni değiştiriyorsa o dosyada çalışmayı durdur ve devir/koordinasyon kaydı oluştur.
4. Sadece görev bölümünün klasöründe çalış; ortak interface veya entegrasyon dosyalarına yalnızca görev gerçekten gerektiriyorsa dokun.
5. Her anlamlı kontrol noktasından sonra `ACTIVE_TASK.md` içindeki `Mevcut kontrol noktası` ve `Sonraki adım` alanlarını güncelle.
6. Görev sonunda `STATUS.md` dosyasını güncelle, `WORKLOG.md` dosyasına tarihli kayıt ekle ve başka kişiye ihtiyaç varsa `HANDOFF.md` içine açık teslim kaydı yaz.
7. `ACTIVE_TASK.md` durumunu `DONE`, `BLOCKED` veya `IDLE` olarak kapat. Test edilmemiş işi tamamlanmış gösterme.

Bir görev, kod veya belge değişmiş olsa bile bu kayıtlar güncellenmeden tamamlanmış sayılmaz.

## Doğru Bölüme Yazma

- Otonomi, ROS2, Gazebo ana entegrasyonu ve donanım sürücüleri: `workspaces/rover_core/`; ana sorumlu Oğuzhan.
- AI/perception: `workspaces/ai_perception/`; ana sorumlular İlker + Baran. Her görevde gerçek görev sahibini yaz; paylaşım net değilse uydurma, `TBD` yaz.
- Ground Station, backend, MQTT/WebSocket ve uzak iletişim: `workspaces/ground_station/`; ana sorumlu Zeynep.
- Sümeyye ve Tuna Çakar Hoca için şu anda ayrı çalışma alanı yoktur. Gereken bilgi ilgili `docs/` belgesine veya koordineli işse `_shared` alanına kaydedilir; kendiliğinden yeni kişi klasörü oluşturma.
- Elektrik/elektronik ile operasyon gibi henüz atanmamış işler: `workspaces/_unassigned/`.
- Gerçekten ortak entegrasyon oturumu: `workspaces/_shared/`; bu alan için tek bir koordinatör belirtilmelidir.

Kişi adına yapılmamış bir işi o kişi yapmış gibi kaydetme. `AI aracı`, `İnsan sorumlu` ve `Yapılan işlem` alanlarını ayrı yaz.

## Kaynak Dosya Kuralı

`sources/` klasörü mevcutsa dışarıdan gelen referans materyal alanıdır. Bir görev açıkça istemedikçe bu klasördeki dosyaları düzenleme, taşıma veya silme; önce kaynak ve sahiplik bilgisini kontrol et.

## Değişiklik Prensipleri

- Kesinleşmeyen tarih, teknik değer, model, pinout, voltaj, topic veya protokol alanını uydurma; `TBD / Need decision` olarak bırak.
- ROS2, MQTT, JSON şema veya modül interface değişirse ilgili docs dosyasını güncelle.
- Kod eklendiğinde simülasyon, fake data ve gerçek donanım interface'lerinin ayrımını koru.
- Donanım gelene kadar varsayılan hedef sanal ortamdır: fake publisher, Gazebo, kayıtlı veri ve bench emülasyonu.
- Ground Station doğrudan ROS2'ye bağlanmak yerine gateway/API katmanı üzerinden tasarlanmalıdır.
- Video akışı için MQTT kullanma; WebRTC veya RTSP seçeneklerini değerlendir.
- Tehlikeli nesne/mayın örneklerinde sadece inert hedef, simülasyon ve yetkili test yaklaşımını yaz.

## Beklenen Mimari Dil

```text
ROS2 = rover iç dili
MQTT/API = rover dış dünya dili
Gazebo = ortak digital twin/test ortamı
Module = capability sağlayan takılabilir görev sistemi
```

## Dokümantasyon Güncelleme Kuralı

Önemli kararlar:

- [DECISIONS.md](DECISIONS.md) dosyasına kısa kayıt ekle.

Durum değişiklikleri:

- [PROJECT_STATUS.md](PROJECT_STATUS.md) dosyasını güncelle.
- Sorumlu bölümün `workspaces/<alan>/STATUS.md` ve `WORKLOG.md` dosyalarını güncelle.

Aktif çalışma ve çakışma bilgisi:

- Sorumlu bölümün `workspaces/<alan>/ACTIVE_TASK.md` dosyasını güncelle.
- Başka bölüme veya kişiye aktarılacak iş varsa `workspaces/<alan>/HANDOFF.md` dosyasını güncelle.

Interface değişiklikleri:

- [docs/10_interfaces_protocols/rover_communication_interface_v1.md](docs/10_interfaces_protocols/rover_communication_interface_v1.md) dosyasını ve gerekiyorsa `interfaces/examples/` örneklerini güncelle.

Gazebo kullanımı veya simülasyon profili değişiklikleri:

- [docs/08_simulation_gazebo/setup_and_usage.md](docs/08_simulation_gazebo/setup_and_usage.md) ve [docs/08_simulation_gazebo/multi_user_profiles.md](docs/08_simulation_gazebo/multi_user_profiles.md) dosyalarını kontrol et.
