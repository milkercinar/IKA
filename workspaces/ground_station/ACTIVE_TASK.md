# Aktif Görev - Ground Station

Status: IN_PROGRESS

- Son güncelleme: 2026-11-26
- Ana sorumlu: Zeynep Çakır
- Görev sahibi: Zeynep Çakır
- Çalışan AI/kişi: Zeynep Çakır (kod, test, kayıt taslakları; önce bulutta çalıştırıldı). Zeynep betikle ekledi, testleri ve canlı denemeyi Mac'inde yaptı.
- Görev kimliği: GS-HARDWARE-GNSS-001 (W06, 30 Kas - 06 Ara)
- Branch: `feature/ground-station-hardware-gnss` (develop `1b47ed9` üzerinden)
- Amaç: Donanım teslim durumunu ölçüldü / geldi / gelecek / gelmedi olarak ayrı göstermek; GNSS fix kalitesi düşükken mutlak konum iddiasını engellemek; Fake/Gazebo regresyonu.
- Ortak bileşen: `config/hardware/bom.yaml` ve MQTT contract yalnız okunur.
- Son doğrulama: 2026-11-26 bulut + macOS, Fake Rover ile (testler ve canlı deneme).
- Blokaj notu: Gazebo regresyonu TURAN (100.116.115.40) çevrimdışı olduğu için bekliyor. Fix alanı için Oğuzhan'ın kararı bekleniyor.
- Sonraki adım: PR merge; TURAN açılınca Gazebo regresyonu; W07.
