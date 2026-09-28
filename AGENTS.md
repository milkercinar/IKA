# AGENTS.md - İKA Proje Talimatları

Bu klasör İKA - Modüler Otonom Keşif ve Görev Roverı projesidir.

## Her Görevde Önce Oku

1. `AI_AGENT_GUIDE.md`
2. `AI_CONTEXT.md`
3. `PROJECT_STATUS.md`
4. `workspaces/README.md`
5. Görevin teknik bölümündeki `STATUS.md`, `ACTIVE_TASK.md` ve `HANDOFF.md`
6. Görev alanına ait `docs/` belgeleri

## Teknik Bölüm Seçimi

- `workspaces/rover_core/`: Otonomi, ROS2, Gazebo ana entegrasyonu ve embedded/hardware; ana sorumlu Oğuzhan.
- `workspaces/ai_perception/`: AI/perception; ana sorumlular İlker + Baran.
- `workspaces/ground_station/`: Ground Station, backend, MQTT/WebSocket ve IoT; ana sorumlu Zeynep.
- `workspaces/_shared/`: Planlı ortak entegrasyon; tek koordinatör zorunlu.
- `workspaces/_unassigned/`: Sahibi veya teknik bölümü henüz belirlenmemiş işler.

Sümeyye ve Tuna Çakar Hoca için şimdilik ayrı workspace yoktur. Rolleri `docs/` içinde kayıtlıdır; kendiliğinden kişi klasörü oluşturma.

## Zorunlu Çalışma Kaydı

- Görevin teknik bölümünü ve insan görev sahibini belirle; belli değilse `_unassigned` kullan ve atama uydurma.
- Düzenlemeden önce bölümün `ACTIVE_TASK.md` dosyasını `ACTIVE` yap; amaç, görev sahibi, çalışan AI/kişi, ortak bileşen ve planlanan dosyaları yaz.
- Bütün `workspaces/*/ACTIVE_TASK.md` dosyalarını tara. Aynı ortak dosya başka aktif görevdeyse düzenleme yapma; kendi bölümünde öneri hazırla ve `HANDOFF.md` kaydı aç.
- Her anlamlı kontrol noktasında mevcut durum, doğrulama ve sonraki adımı güncelle.
- Görev sonunda bölümün `STATUS.md` dosyasını güncelle, `WORKLOG.md` dosyasına tarihli kayıt ekle, gerekiyorsa `HANDOFF.md` yaz ve aktif görevi gerçek sonucuna göre kapat.
- Bölümde birden fazla sorumlu varsa işi fiilen üstlenen kişiyi `Görev sahibi` alanında yaz.
- AI tarafından yapılan işi insan ekip üyesi yapmış veya doğrulamış gibi gösterme.
- Test çalıştırılmadıysa açıkça yaz.

## Mimari ve Simülasyon Kuralları

- ROS2 rover iç dili; MQTT/API rover dış dünya dilidir.
- Video MQTT ile taşınmaz; WebRTC veya RTSP kararı TBD'dir.
- Donanım gelene kadar varsayılan sıra fake data -> Gazebo -> recorded/bench -> gerçek rover'dır.
- Fake, Gazebo ve gerçek driver üst katmanda aynı interface sözleşmesini korumalıdır.
- Workspace yapısı bölüm bazlıdır; paralel Gazebo/ROS2 runtime profilleri gerektiğinde kişi bazında kalabilir.
- Runtime profilleri `docs/08_simulation_gazebo/multi_user_profiles.md` içindedir.
- Ortak `integration` profili yalnızca `workspaces/_shared/ACTIVE_TASK.md` içinde tek koordinatör varken kullanılır.
- Interface değişikliklerinde `docs/10_interfaces_protocols/rover_communication_interface_v1.md` ve `interfaces/examples/` birlikte güncellenir.

## Dosya Güvenliği

- Mevcut kullanıcı değişikliklerini geri alma veya silme.
- `sources/` mevcutsa dış referans alanıdır; görev açıkça istemedikçe içeriğini değiştirme.
- Kesinleşmemiş teknik değer, tarih, donanım modeli veya sorumluyu uydurma; `TBD / Need decision` yaz.
- Tehlikeli nesne/mayın tarafında yalnızca simülasyon, inert hedef ve yetkili güvenli test yaklaşımı kullan.
