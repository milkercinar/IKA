# Presentation Outline

Önerilen sunum sırası:

1. Genel Proje Vizyonu.
2. Temel Rover Platformu.
3. Sistem Mimarisi.
4. Otonomi / Haritalama.
5. AI / Algılama.
6. Yer İstasyonu.
7. Modüler Görev Sistemleri.
8. Final Görev Senaryosu.
9. Yol Haritası.

## Eklenmesi Önerilen Sayfalar

### Sistem Mimarisi ve Entegrasyon

Tek görselde tüm sistem:

```text
Sensörler -> Jetson/ROS2 -> Otonomi -> AI -> Araç Kontrolü -> MQTT/4G -> Yer İstasyonu
```

Gazebo bu mimarinin simülasyon karşılığı olarak gösterilmelidir.

### Modüler Görev Sistemleri ve Gelecek Vizyonu

Rover ortada, etrafında takılabilir modüller:

- Drone Dock.
- Kumsal Temizleyici.
- Robot Kol + Numune İstasyonu.
- Zemin/Tehlikeli Nesne Tarama Modülü.

### Geliştirme Yol Haritası

```text
Gazebo simülasyonu -> temel rover entegrasyonu -> otonom sürüş
-> AI entegrasyonu -> yer istasyonu -> saha testleri
-> 1. dönem final sistemi -> 2. dönem Drone Dock -> diğer modüller
```

### Final Görev Senaryosu

Akış:

```text
Operatör haritadan alan seçer
-> rover otonom gider
-> LiDAR ile haritalar
-> AI çevreyi analiz eder
-> tespitleri koordinatlandırır
-> yer istasyonuna gönderir
-> gerektiğinde modül kullanılır
-> görev raporu oluşur
```

