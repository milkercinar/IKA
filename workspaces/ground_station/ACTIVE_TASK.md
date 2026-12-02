# Aktif Görev - Ground Station

Status: REVIEW

- Son güncelleme: 2026-12-03
- Ana sorumlu: Zeynep Çakır
- Görev sahibi: Zeynep Çakır
- Çalışan AI/kişi: Zeynep Çakır (kod, belgeler, ekran kaydı aracı, test, kayıt taslakları). Zeynep Mac'te uyguladı ve EXP_GCS_008 ekran kaydını koşturdu.
- Görev kimliği: GS-HANDOFF-001 (W14, W13 ikinci satırın Fake kısmı)
- Branch: `feature/gs-handoff-package`
- Amaç: Demo paketinde Fake/Gazebo/Physical kaynaklarını açıkça etiketlemek (ekran, olay kaydı, kayıtlar); UI/backend şeması, metrikler, açık hatalar ve kullanım kılavuzunu teslim etmek; bağlantı kopması testlerinin ekran kaydını saklamak.
- Ortak bileşen: MQTT contract ve şemalar yalnız okunur; değişmedi. Olay nesnesine geriye uyumlu `source` alanı.
- Son doğrulama: 2026-12-03 backend 203 passed; frontend 103 passed + build (A'da geçti). EXP_GCS_008: PASSED, 10/10 kontrol geçti (S0–S8: rover, broker ve backend kesintisi ve dönüşü ekranda görüldü).
- Blokaj notu: Gazebo ve fiziksel kayıt TURAN/W11 sonrası; açık hatalar `ground_station/TESLIM.md` H1–H11.
- Sonraki adım: PR incelemesi ve merge; H1 düzeltmesi; Gazebo tekrarları TURAN uyanınca.
