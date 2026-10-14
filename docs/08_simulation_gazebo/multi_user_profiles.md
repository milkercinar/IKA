# Multi-user Gazebo Profiles

Bu dosya, ekip üyelerinin aynı ağda, aynı makinede veya aynı MQTT altyapısında birbirinin geliştirme oturumuna karışmadan çalışması için proje içi profil standardını tanımlar.

## Ayrılmış Profiller

| Profil | Teknik bölüm | ROS_DOMAIN_ID | Modern Gazebo partition | Geliştirme rover kimliği |
| --- | --- | ---: | --- | --- |
| `oguzhan` | Otonomi/entegrasyon | 41 | `ika_oguzhan` | `ika-dev-oguzhan` |
| `ilker` | AI/perception | 42 | `ika_ilker` | `ika-dev-ilker` |
| `baran` | Ground Station/IoT | 43 | `ika_baran` | `ika-dev-baran` |
| `zeynep` | Ground Station/IoT | 44 | `ika_zeynep` | `ika-dev-zeynep` |
| `muhammed_ali` | AI/perception | 45 | `ika_muhammed_ali` | `ika-dev-muhammed-ali` |
| `integration` | Planlı ortak test | 49 | `ika_integration` | `ika-sim-integration` |

Bu değerler proje içi rezervasyondur. Değişiklik gerekiyorsa tek bir kişi kendi başına değiştirmez; karar kaydı ve bu tablo birlikte güncellenir.

Ahmet Bağcı, Sümeyye ve Tuna Çakar Hoca'nın varsayılan simülasyon profili yoktur. Mekanik ekip canonical CAD/BOM ve üretim kayıtlarını `workspaces/mechanical/` altında yönetir; Gazebo import ve davranış doğrulaması Oğuzhan'ın Rover Core alanına açık handoff ile geçer. Bir mekanik ekip üyesinin doğrudan ROS/Gazebo profiline ihtiyacı doğarsa domain değeri rastgele seçilmez; ADR ve bu tablo birlikte güncellenir.

## İzolasyon Katmanları

Bir kişisel oturumda aşağıdaki değerlerin hepsi profile ait olmalıdır:

- ROS2 keşfi: `ROS_DOMAIN_ID`.
- Gazebo transport: modern Gazebo için `GZ_PARTITION`.
- Rover ve entity adı.
- ROS namespace kullanılmaz; canonical topic'ler global absolute kalır. ROS keşif izolasyonu `ROS_DOMAIN_ID` ile sağlanır.
- MQTT `<rover_id>` alanı.
- Backend/UI portu gerekiyorsa kişiye özel port; değer aktif görev kaydına yazılır.
- Log, rosbag ve çıktı dizini.

Canonical launch'a namespace eklemek bir izolasyon yöntemi değildir ve absolute topic contract'ını bozar. Yalnızca bir kayıtlı profil bileşenini değiştirmek de tam izolasyon sağlamaz. Örneğin ROS domain ayrı olsa bile aynı MQTT rover kimliği kullanılırsa Ground Station verileri karıştırabilir.

## Kişisel Oturum Kuralı

Normal geliştirmede `integration` profili kullanılmaz. Her kişi kendi profiliyle:

1. Kendi Gazebo dünyasını açar.
2. Kendi rover/entity kimliğini kullanır.
3. Yalnızca kendi MQTT topic ağacına yayın yapar.
4. Çıktılarını ilgili teknik bölüm alanında veya profile özel geçici çıktı dizininde tutar.
5. Ortak dosyaya geçmesi gereken sonucu `HANDOFF.md` ile teslim eder.

## Ortak Entegrasyon Oturumu

`integration` profili yalnızca şu koşullarda kullanılır:

- Tek bir entegrasyon koordinatörü `workspaces/_shared/ACTIVE_TASK.md` içinde yazılıdır.
- Katılımcılar test senaryosu ve beklenen interface sürümünde anlaşmıştır.
- Aynı anda tek world ve tek `/clock` kaynağı vardır.
- Ortak entity adını yalnızca koordinatör spawn eder.
- MQTT retained mesaj ve önceki test kalıntıları kontrol edilmiştir.
- Test sonucu `workspaces/_shared/WORKLOG.md` ve ilgili teknik bölüm günlüklerine işlenir.

Ortak test sırasında bir kişi kendi bileşeninde değişiklik yapmak zorunda kalırsa doğrudan entegrasyon ortamında belirsiz değişiklik yapmaz; değişikliği kendi profilinde doğrular ve tekrar entegrasyona getirir.

## Dosya Çakışması Kontrolü

Gazebo oturum izolasyonu dosya çakışmasını çözmez. Düzenleme öncesi:

```bash
rg -n "^(Status: ACTIVE|- Planlanan dosyalar:|- Ortak bileşen:)" workspaces/*/ACTIVE_TASK.md
```

Aynı ortak dosya başka bir aktif görevdeyse:

- Dosyayı düzenleme.
- Kendi teknik bölüm klasöründe öneri veya patch notu hazırla.
- `HANDOFF.md` kaydı aç.
- Mevcut sahibin işi bitirmesini veya açık devir vermesini bekle.

## Frozen Gazebo Note

Gazebo Fortress seçilmiştir; `GZ_PARTITION` kullanılır. Gazebo Classic current architecture değildir ve ADR olmadan eklenmez.

## Güvenli Varsayılan

Profil bilgisi bilinmiyorsa simülasyon başlatma. Önce ilgili teknik bölüm alanını ve bu tabloyu oku. Ortak `integration` profiline kendiliğinden geçme.
