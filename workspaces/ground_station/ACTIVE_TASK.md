# Aktif Görev - Ground Station

Status: IN_REVIEW

- Son güncelleme: 2026-11-26
- Ana sorumlu: Zeynep Çakır
- Görev sahibi: Zeynep Çakır
- Çalışan AI/kişi: Zeynep Çakır (AI aracı; kodu, testi ve kayıt taslaklarını yazdı, önce bulutta çalıştırdı). Zeynep değişikliği betikle ekledi ve testleri kendi Mac'inde çalıştırdı.
- Görev kimliği: GS-FAKE-RECONNECT-001
- Branch: `feature/fake-rover-reconnect` (develop `c5e6118` üzerinden)
- Amaç: Fake Rover broker geri gelince en geç ~10 sn'de yeniden bağlansın (Gateway ve backend ile aynı sınır).
- Ortak bileşen: MQTT contract yalnız okunur, değiştirilmedi.
- Değişen dosyalar: `ros2_ws/src/rover_mock/standalone/src/rover_mock_gateway/fake_rover.py`, `ros2_ws/src/rover_mock/standalone/tests/test_reconnect.py` (yeni); bu kayıtlar.
- Son doğrulama: 2026-11-26 macOS: Fake Rover 21 passed.
- Blokaj notu: Yok. Sıradaki G03 simülasyon provası TURAN'ın açılmasını (10 gündür çevrimdışı) ya da Oğuzhan'ın bilgisayarını bekliyor.
- Sonraki adım: PR incelemesi ve merge; ardından G03 provası.
