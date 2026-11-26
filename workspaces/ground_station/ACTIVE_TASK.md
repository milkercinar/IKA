# Aktif Görev - Ground Station

Status: IN_PROGRESS

- Son güncelleme: 2026-11-26
- Ana sorumlu: Zeynep Çakır
- Görev sahibi: Zeynep Çakır
- Çalışan AI/kişi: Zeynep Çakır (prova planı, betikler, kayıt taslakları). Zeynep provayı kendi Mac'inde yürüttü.
- Görev kimliği: GS-G03-REHEARSAL-001 (G03 ortak kapısı, 29 Kas)
- Branch: `feature/g03-prova-kaydi` (develop `1ae9db0` üzerinden)
- Amaç: GS'den alan seçip taramayı başlatmak; Gazebo'daki rover'ın Gateway üzerinden taraması ekranda görünsün.
- Ortak bileşen: MQTT contract yalnız okunur; Oğuzhan'ın `rover_gateway` ve sim paketlerine dokunulmaz.
- Son doğrulama: 2026-11-26 macOS, Fake Rover ile uçtan uca prova tamam (tarama completed, 1 şüpheli, broker kesintisinden aynı saniyede dönüş).
- Blokaj notu: TURAN (100.116.115.40) Tailscale'de 10 gündür çevrimdışı; Gazebo + Gateway kısmı fiziksel erişim bekliyor.
- Sonraki adım: TURAN açılınca develop'ı çek, sim imajını yeniden kur, headless sim + Gateway, GS `MQTT_HOST=100.116.115.40`.
