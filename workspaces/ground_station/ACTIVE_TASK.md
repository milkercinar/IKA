# Aktif Görev - Ground Station

Status: REVIEW

- Son güncelleme: 2026-12-17
- Ana sorumlu: Zeynep Çakır
- Görev sahibi: Zeynep Çakır
- Çalışan AI/kişi: Zeynep Çakır (kod, test, kayıt taslakları). Zeynep Mac'te uyguladı.
- Görev kimliği: GS-MISSION-DB-001 (TESLIM.md H3)
- Branch: `feature/gs-mission-db`
- Amaç: Görevler, rapor verisi ve olaylar SQLite dosyasında saklansın; backend yeniden açılınca görev listesi ve eski görevlerin raporu yerinde olsun.
- Ortak bileşen: MQTT contract ve şemalar yalnız okunur; değişmedi. HTTP/WS uçları değişmedi; yeni anahtar `GS_DB` (UI_CONTRACT_FREEZE.md).
- Son doğrulama: 2026-12-17 backend 239 passed; frontend 145 passed + build; EXP_GCS_008 12/12 (bulut). Mac sonuçları PR'da.
- Blokaj notu: Gazebo ile yeniden başlatma denemesi TURAN uyanınca.
- Sonraki adım: PR incelemesi ve merge; sonra TESLIM.md H2/H4.
