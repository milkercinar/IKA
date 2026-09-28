# Vision and Scope

## Vizyon

İKA, yalnızca tek görev yapan bir araç değil; üzerinde farklı görev paketleri taşıyabilen bir otonom kara robotu platformudur.

Bu yüzden proje üç seviyede düşünülmelidir:

1. Ana platform: Paletli gövde, güç, motorlar, temel elektronik.
2. Otonomi ve zeka: ROS2, sensör füzyonu, navigation, AI/perception.
3. Görev modülleri: Drone Dock, kumsal temizleyici, robot kol, zemin tarama vb.

## İlk Dönem Kapsamı

İlk dönem odağı ana rover platformunun çalışır hale gelmesi olmalıdır:

- Gazebo simülasyonu.
- ROS2 temel mimari.
- Sensör entegrasyonu.
- Haritalama ve localization.
- Temel navigation.
- Ground Station fake/Gazebo entegrasyonu.
- AI pipeline'ın sanal veya kayıtlı veriyle çalışması.

## İkinci Dönem Kapsamı

Drone Dock ikinci dönem projesi olarak konumlandırılmıştır.

Bu dönemde hedef:

- Rover arkasına çekiyle bağlanan dock.
- Ayrı enerji/batarya taşıyan yapı.
- Drone kalkış/görev/dönüş/iniş/şarj akışı.
- Kara-hava koordinasyonu.
- Rover ile sürekli iletişim.

## Kapsam Dışı veya Sonraki Faz

- Gerçek tehlikeli nesne/mayın operasyonları: Yalnızca yetkili, uzman ve izinli ortamlarda ele alınabilir. Prototip inert hedefler ve simülasyonla kalmalıdır.
- Tam ürünleşmiş endüstriyel güvenlik sertifikasyonu.
- Tüm modüllerin aynı anda bitirilmesi.

