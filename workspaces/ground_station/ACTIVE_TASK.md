# Aktif Görev - Ground Station

Status: REVIEW

- Son güncelleme: 2026-12-22
- Ana sorumlu: Zeynep Çakır
- Görev sahibi: Zeynep Çakır
- Çalışan AI/kişi: Zeynep Çakır (kod, test, kayıt taslakları). Zeynep Mac'te uyguladı.
- Görev kimliği: GS-ANY-COMPUTER-001 (her bilgisayarda tek komutla başlatma ve test)
- Branch: `feature/gs-any-computer`
- Amaç: Ground Station Mac, Linux (Gazebo makinesi) ve Windows'ta aynı komutla açılsın ve test edilsin; 28 Aralık sunumu Oğuzhan'ın bilgisayarında. Gazebo ölçüm aracındaki yanlış "kayıp mesaj" hatası düzelsin.
- Ortak bileşen: MQTT contract ve şemalar değişmedi; HTTP/WS uçları değişmedi.
- Son doğrulama: 2026-12-22 bulut (Linux): `gs_test.py` 10/10 adım, `gs_start.py` açma + Ctrl+C, `turan_day.py` Fake Rover ile 6/6. Mac sonuçları PR'da. Windows'ta henüz denenmedi.
- Blokaj notu: Gazebo ölçümleri Gazebo açık bir makinede (Oğuzhan'ın bilgisayarı ya da TURAN).
- Sonraki adım: PR merge; Oğuzhan'ın bilgisayarında `turan_day.py` ve sunum provası.
