# Aktif Görev - Ground Station

Status: DONE

- Son güncelleme: 2026-12-01
- Ana sorumlu: Zeynep Çakır
- Görev sahibi: Zeynep Çakır
- Çalışan AI/kişi: Zeynep Çakır (kod, test, kayıt taslakları). Zeynep Mac'te uyguladı ve canlı denedi.
- Görev kimliği: GS-LIVE-CAMERA-001 (W08)
- Branch: `feature/gs-live-camera`
- Amaç: Ön kameranın canlı görüntüsünü yer istasyonunda, tespit kutularıyla birlikte göstermek; video MQTT'ye girmez.
- Ortak bileşen: MQTT contract yalnız okunur; Fake Rover'a sahte kamera eklendi; ortak `.env.example` değişmedi.
- Son doğrulama: 2026-12-01 backend, Fake Rover ve frontend testleri, build, Mac'te MediaMTX + sahte kamera ile canlı deneme.
- Blokaj notu: Gazebo kamerası için rover tarafında RTSP yayıncısı yok; TURAN uykuda.
- Sonraki adım: W09 eşitlik ve gecikme ölçümü.
