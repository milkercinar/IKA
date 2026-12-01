# Aktif Görev - Ground Station

Status: DONE

- Son güncelleme: 2026-12-01
- Ana sorumlu: Zeynep Çakır
- Görev sahibi: Zeynep Çakır
- Çalışan AI/kişi: Zeynep Çakır (kod, ölçüm aracı, test, kayıt taslakları). Zeynep Mac'te uyguladı ve ölçtü.
- Görev kimliği: GS-PARITY-LATENCY-001 (W09)
- Branch: `feature/gs-parity-latency`
- Amaç: Yer istasyonunun eşitliğini (ekrana giden = roverın gönderdiği; Fake ve Gazebo aynı davranış) ve gecikmesini ölçmek, `EXP_GCS_###` olarak kaydetmek.
- Ortak bileşen: MQTT contract yalnız okunur; Fake Rover ve backend'de küçük değişiklik; `_shared/HANDOFF.md`'ye iki yanıt.
- Son doğrulama: 2026-12-01 EXP_GCS_004 3/3; EXP_GCS_005 A PASSED (rover->ekran p95 10.1 ms, durdur p95 10.0 ms), B PASSED (p95 9.6 ms, durdur p95 11.2 ms), 673 mesajda kayıp/değişen 0.
- Blokaj notu: Gazebo ölçümü için TURAN uyanmalı.
- Sonraki adım: W10 yazılım dondurma.
