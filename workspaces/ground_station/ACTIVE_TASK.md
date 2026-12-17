# Aktif Görev - Ground Station

Status: REVIEW

- Son güncelleme: 2026-12-17
- Ana sorumlu: Zeynep Çakır
- Görev sahibi: Zeynep Çakır
- Çalışan AI/kişi: Zeynep Çakır (kod, test, kayıt taslakları). Zeynep Mac'te uyguladı.
- Görev kimliği: GS-SMALL-FIXES-001 (TESLIM.md H2, H4)
- Branch: `feature/gs-small-fixes`
- Amaç: "Yanıt yok" süresi ayarlanabilir olsun (`GS_NO_ANSWER_S`); backend kazara ağa açılmasın (`GS_HTTP_REMOTE=allowed` olmadan yalnız bu bilgisayar).
- Ortak bileşen: MQTT contract ve şemalar değişmedi; HTTP/WS uçları değişmedi.
- Son doğrulama: 2026-12-17 backend 255 passed (bulut). Mac sonuçları PR'da.
- Blokaj notu: Gazebo yanıt süresi ölçümü TURAN uyanınca.
- Sonraki adım: PR incelemesi ve merge.
