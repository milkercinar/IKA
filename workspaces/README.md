# Teknik Bölüm Çalışma Alanları

Bu klasör, teknik bölümlerin ve onlar adına çalışan AI araçlarının birbirinin dosyalarına gereksiz yere dokunmadan ilerlemesi için oluşturulmuştur. Klasörler kişilere göre değil, sistemin ana çalışma alanlarına göre ayrılır. Kişi bazlı “en son ne yaptı?” hafızası ayrı olarak [../people/README.md](../people/README.md) altında tutulur; her görev hem teknik hem kişisel kayıt bırakır.

Bu alan nihai ürün klasörlerinin yerine geçmez. Bölüm prototipleri ve kayıtları burada başlar; ortak kullanıma hazır çıktı, açık bir entegrasyon/devir adımıyla mevcut ortak `ros2_ws/`, `ai/` veya `ground_station/` ürün alanına alınır. Gazebo ürünü ayrı bir kök `simulation/` klasörü değil, `ros2_ws/src/rover_simulation` paketidir.

## Klasörler

| Klasör | Alan |
| --- | --- |
| [rover_core](rover_core/README.md) | Otonomi, ROS2, Gazebo ana entegrasyonu, embedded/hardware; ana sorumlu Oğuzhan |
| [ai_perception](ai_perception/README.md) | AI/perception; ana sorumlular İlker + Baran |
| [ground_station](ground_station/README.md) | Ground Station, backend, IoT ve uzak iletişim; tek sorumlu Zeynep |
| [electrical_electronics](electrical_electronics/README.md) | Güç, elektrik güvenliği, E-stop, wiring ve elektronik entegrasyon; sorumlu Nisa Koyak |
| [mechanical](mechanical/README.md) | Hardware packaging, canonical CAD, production/as-built handoff; Mechanical Lead Ahmet Bağcı, team member Sümeyye Sultan Çetinkaya |
| [_shared](_shared/README.md) | Planlı ortak entegrasyon; tek koordinatörle |
| [_unassigned](_unassigned/README.md) | Henüz insan sorumlusu veya teknik bölümü belirlenmemiş işler |

Tuna Çakar Hoca'nın advisor rolü proje dokümantasyonunda kayıtlıdır ve ayrı implementation workspace kullanmaz. Ahmet/Sümeyye Sultan Çetinkaya için mekanik işin bağımsız teknik sınırı nedeniyle `workspaces/mechanical/` aktiftir.

## Her Klasördeki Zorunlu Dosyalar

- `README.md`: Alan sınırı ve bağlantılar.
- `CONTRACT_USAGE.md`: Bu alanın exact producer/consumer/topic/schema/adapter kuralları.
- `STATUS.md`: Şu an nerede, ne tamamlandı, ne sırada, ne engelliyor?
- `ACTIVE_TASK.md`: O anda hangi iş, hangi AI/kişi ve hangi dosyalar üzerinde çalışıyor?
- `WORKLOG.md`: Tarihli ve eklemeli çalışma geçmişi.
- `HANDOFF.md`: Başka bölümden beklenen veya başka bölüme teslim edilen işler.

## AI İçin Zorunlu Sıra

1. Dirty/aktif işi koruyarak `git status` kontrol et; temiz yeni görevde `bash scripts/sync_develop.sh` çalıştır.
2. [../AI_AGENT_GUIDE.md](../AI_AGENT_GUIDE.md) ve [GIT_WORKFLOW.md](../docs/04_software/GIT_WORKFLOW.md) dosyalarını oku.
3. `people/registry.yaml` ile gerçek insan sahibini çöz; onun `PROFILE.md` ve en yeni `AI_WORKLOG.md` kaydını oku.
4. Görevin teknik bölümündeki `README.md`, `CONTRACT_USAGE.md`, `STATUS.md`, `ACTIVE_TASK.md` ve `HANDOFF.md` dosyalarını oku.
5. Bütün teknik bölüm alanlarındaki `ACTIVE_TASK.md` dosyalarını çakışma için tara.
6. Güncel `develop`tan feature branch aç; görev kaydını `ACTIVE` yap ve insan görev sahibi/planlanan dosyaları yaz.
7. Her anlamlı kontrol noktasında mevcut durum ve sonraki adımı güncelle.
8. Görev sonunda `STATUS.md`, `WORKLOG.md`, gerekiyorsa `HANDOFF.md`, gerçek sahibin `people/<person_id>/AI_WORKLOG.md` dosyasını ve proje genelini etkiliyorsa [../PROJECT_STATUS.md](../PROJECT_STATUS.md) dosyasını güncelle.
9. Test/review sonrası feature'ı `develop`a entegre et, `origin/develop`a push et ve integrated commit'i kaydet; `main`e dokunma.
10. Aktif görevi gerçek sonuca göre `DONE`, `BLOCKED`, `PAUSED` veya `IDLE` durumuna getir.
11. Değişen dosyalar, doğrulamalar, unresolved/TBD, exact next step, handoff alıcısı ve paylaşım durumu kişisel kayıtta yer almadan sohbeti bitirme.

Hızlı çakışma taraması:

```bash
rg -n "^(Status: ACTIVE|- Planlanan dosyalar:|- Ortak bileşen:)" workspaces/*/ACTIVE_TASK.md
```

## Kayıt İlkeleri

- `İnsan görev sahibi` ve `Çalışan AI/kişi` ayrı alanlardır.
- Bir AI'nın yaptığı değişiklik, insan ekip üyesi yapmış gibi gösterilmez.
- Bölümde birden fazla sorumlu varsa işi fiilen üstlenen kişi `Görev sahibi` alanında yazılır.
- Test çalıştırılmadıysa açıkça yazılır.
- Belirsiz atama veya teknik karar uydurulmaz; `TBD` kalır.
- Günlük geçmişi geriye dönük yeniden yazmak yerine yeni kayıt eklenir; maddi hata düzeltilirse düzeltme notu eklenir.
- Başka bölümün kayıt dosyası sessizce güncellenmez.
- Teknik `WORKLOG.md` kişi geçmişinin yerine geçmez. AI, gerçek görev sahibinin kişisel günlüğünü ayrıca günceller; birden fazla isimli ortak rolde yalnız fiili sahip(ler)e yazar.

## Ortak Dosya Kuralı

`interfaces/`, `docs/10_interfaces_protocols/`, `compatibility/`, accepted BOM/CAD handoff ve ortak ürün klasörleri paylaşılan alanlardır. Aynı ortak dosyada aynı anda tek aktif görev sahibi olabilir. Çakışma varsa ikinci bölüm kendi klasöründe öneri hazırlar ve `HANDOFF.md` ile teslim eder.

## Gazebo Kuralı

Workspace yapısı bölüm bazlıdır; eşzamanlı Gazebo/ROS2 oturumlarını ayıran runtime profilleri ise gerektiğinde kişi bazında kalabilir. Ortak `integration` profili yalnızca planlı testte ve `workspaces/_shared/ACTIVE_TASK.md` içinde tek koordinatör yazıldığında kullanılır. Profil değerleri [../docs/08_simulation_gazebo/multi_user_profiles.md](../docs/08_simulation_gazebo/multi_user_profiles.md) içindedir.
