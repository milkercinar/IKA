# Decisions - Architecture Decision Log

Bu dosya kısa karar kayıtları içindir. Yeni karar eklerken en üste ekleyin.

Format:

```text
## YYYY-MM-DD - Karar Başlığı

Status: Proposed | Accepted | Superseded | TBD

Context:
- ...

Decision:
- ...

Consequences:
- ...
```

## 2026-09-28 - Workspaces Teknik Bölümlere Göre Ayrılacak

Status: Accepted

Context:
- Kişi başına klasör yaklaşımı, aynı teknik bölümde birlikte çalışan İlker ve Baran için gereksiz ayrım oluşturuyordu.
- Çalışma yapısının organizasyon şemasından çok sistem mimarisini yansıtması isteniyor.

Decision:
- Aktif çalışma klasörleri `rover_core`, `ai_perception` ve `ground_station` olacak.
- Oğuzhan `rover_core`, İlker + Baran ortak `ai_perception`, Zeynep `ground_station` bölümünde ilerleyecek.
- `_shared` ve `_unassigned` koordinasyon alanları korunacak.
- Sümeyye ve Tuna Çakar Hoca için şimdilik ayrı workspace oluşturulmayacak; rolleri kalıcı proje dokümantasyonunda kalacak.
- Gazebo/ROS2 runtime profilleri eşzamanlı oturum izolasyonu için gerektiğinde kişi bazında kalabilir.

Consequences:
- Teknik alanın durumu tek yerde izlenecek.
- İlker ve Baran aynı AI günlüğü ve handoff alanını paylaşacak; her görevde gerçek görev sahibi ayrıca yazılacak.
- Önceki kişi bazlı workspace kararı bu kararla değiştirilmiştir.

## 2026-09-28 - Kişi Bazlı Çalışma Alanları ve Zorunlu AI Günlüğü

Status: Superseded by "Workspaces Teknik Bölümlere Göre Ayrılacak"

Context:
- Birden fazla kişi ve AI aracı aynı proje klasöründe çalışacak.
- Ortak durum dosyaları eşzamanlı düzenlemede çakışabilir ve önceki oturumların bağlamı kaybolabilir.

Decision:
- Her kişi `workspaces/<kisi>/` altında ayrı çalışma, durum, aktif görev, günlük ve devir kayıtlarına sahip olacak.
- AI araçları işe başlamadan önce aktif görev kaydı açacak; anlamlı kontrol noktalarında kaydı güncelleyecek; görev sonunda durum, iş günlüğü ve devir dosyalarını tamamlayacak.
- Ortak dosyalar düzenlenmeden önce bütün kişi alanlarındaki aktif görevler kontrol edilecek.

Consequences:
- Başka bir AI veya ekip üyesi projeyi yeniden okuduğunda kimin hangi seviyede olduğunu görebilecek.
- Çoğu ilerleme kaydı kişi klasöründe kalacağı için ortak dosya çakışmaları azalacak.
- Kayıt güncellemesi görev kabul kriterinin parçası olacak.

## 2026-09-28 - Paralel Gazebo Geliştirme Profilleri

Status: Accepted

Context:
- Aynı ağda veya aynı makinede birden fazla ROS2/Gazebo oturumu birbirini keşfedebilir.
- Aynı entity, rover kimliği veya MQTT topic'i kullanılırsa test verileri karışabilir.

Decision:
- Normal geliştirmede her kişi ayrı `ROS_DOMAIN_ID`, Gazebo partition ve geliştirme rover kimliği kullanacak.
- Ortak entegrasyon profili yalnızca koordineli test sırasında kullanılacak.
- Ayrılan aktif proje içi domain numaraları 41-44, ortak entegrasyon domain'i 49 olacaktır. Yeni profile ihtiyaç olursa yeni değer karar ile eklenir.

Consequences:
- Kişisel simülasyon oturumları varsayılan olarak birbirinden izole olur.
- Ortak entegrasyon testi bilinçli olarak aynı profile geçmeyi gerektirir.
- Gazebo sürümü kesinleşince partition mekanizması doğrulanmalı; Gazebo Classic seçilirse eşdeğer master/port izolasyonu belgelenmelidir.

## 2026-09-28 - ROS2 İç Dil, MQTT/API Dış Dil

Status: Accepted

Context:
- Rover tarafında düşük gecikmeli robotik entegrasyon, sensörler, navigation ve control için ROS2 gerekiyor.
- Yer istasyonu, uzaktan haberleşme ve görev komutları için ağ dostu bir sınır katmanı gerekiyor.

Decision:
- Rover iç mimarisinde ROS2 kullanılacak.
- Rover dış dünya haberleşmesinde MQTT/API yaklaşımı kullanılacak.
- Gateway katmanı MQTT komutlarını ROS2 aksiyon/topic/service yapılarına çevirecek.

Consequences:
- Ground Station doğrudan ROS2 karmaşıklığına bağlanmayacak.
- Simülasyon ve gerçek rover aynı komut/telemetri sözleşmesini paylaşabilecek.

## 2026-09-28 - Gazebo Ortak Test Ortamı

Status: Accepted

Context:
- Gerçek donanım gelmeden Ground Station, AI ve otonomi geliştirmesi yapılmalı.
- Ekip üyelerinin ortak test ortamına ihtiyacı var.

Decision:
- Gazebo ortak simülasyon ve test ortamı olarak kullanılacak.
- Geliştirme sırası fake data -> Gazebo -> recorded/bench test -> gerçek rover olacak.

Consequences:
- Interface contract erken sabitlenmeli.
- Gerçek donanım gelince simülasyonda çalışan akışların korunması hedeflenmeli.

## 2026-09-28 - Drone Dock İkinci Dönem Modülü

Status: Accepted

Context:
- Drone Dock yüksek karmaşıklık içeriyor: kara-hava koordinasyonu, hassas iniş, şarj, ayrı enerji sistemi.
- İlk dönemde ana rover platformunun olgunlaşması daha kritik.

Decision:
- Drone Dock ikinci dönem projesi olarak konumlandırıldı.

Consequences:
- İlk dönem ana rover, otonomi, AI, Ground Station ve interface mimarisine odaklanacak.
- Modüler bağlantı standardı ilk dönemden düşünülmeli.
