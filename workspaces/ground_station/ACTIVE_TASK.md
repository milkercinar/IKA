# Aktif Görev - Ground Station

Status: REVIEW

- Son güncelleme: 2026-12-02
- Ana sorumlu: Zeynep Çakır
- Görev sahibi: Zeynep Çakır
- Çalışan AI/kişi: Zeynep Çakır (kod, test, kayıt taslakları). Zeynep Mac'te uyguladı ve ekranda denedi.
- Görev kimliği: GS-VOICE-DRAFTS-001 (W08)
- Branch: `feature/gs-voice-drafts`
- Amaç: Sesli veya yazılı operatör isteğini, operatörün onaylayacağı tek bir üst düzey görev taslağına çevirmek (git, tara, dur, eve dön). Taslak kendisi hiçbir şey göndermez; motor/hız komutu ve güvenlik atlatma reddedilir.
- Ortak bileşen: MQTT contract yalnız okunur; değişmedi. Fake Rover değişmedi.
- Son doğrulama: 2026-12-02 backend 136 (+2 broker) test, frontend 92 test + build; Mac Safari mikrofonu çalıştı; bulutta Fake Rover ile git/tara/acil dur taslakları onaylanıp çalıştı, sürüş komutu reddedildi.
- Blokaj notu: Yok. Fotoğraf/incele/rapor eylemleri sözleşmede komut bekliyor (TBD).
- Sonraki adım: PR incelemesi ve merge; W09 tam simülasyonda deneme.
