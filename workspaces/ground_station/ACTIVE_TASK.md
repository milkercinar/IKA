# Aktif Görev - Ground Station

Status: IN_REVIEW

- Son güncelleme: 2026-11-25
- Ana sorumlu: Zeynep Çakır
- Görev sahibi: Zeynep Çakır
- Çalışan AI/kişi: Zeynep Çakır (AI aracı; kodu, testleri ve kayıt taslaklarını yazdı, önce bulutta mosquitto + Fake Rover + backend + ekran ile broker ve backend kesintisini denedi). Zeynep dosyaları kurulum sayfasındaki betiklerle Mac'ine ekledi, testleri ve canlı denemeyi kendisi çalıştırdı.
- Görev kimliği: GS-EVENTS-RECONNECT-001 (ekip planı Ground W05)
- Branch: `feature/gs-events-reconnect` (`feature/gs-perception-view` / PR #33 üzerinden; önce PR #33 merge edilmeli)
- Amaç: (1) Olay kaydı: bağlantı koptu/geri geldi, komut gitti/engellendi, görev ve tarama durumu değişti, rover sustu gibi olayların zamanlı listesi; (2) broker ve backend kesintisinden sonra kendiliğinden toparlanmanın testi ve kanıtı; (3) 2B/3B senkron: tarama alanı, rota, şüpheli noktalar ve hedef 3B görünümde de.
- Ortak bileşen: MQTT registry 1.1.0 / payload 1.0.0 yalnız okunur, değiştirilmedi.
- Değişen dosyalar: `ground_station/backend/{README.md, src/gs_backend/{config.py, main.py, transport.py, events.py (yeni)}, tests/{test_events.py, test_reconnect.py} (yeni)}`; `ground_station/frontend/{README.md, src/{types,roverState,roverState.test,useRover,TopBar,MissionPanel,CloudView,App}.ts(x), styles.css, src/{events.ts, events.test.ts, EventPanel.tsx, scene3d.ts, scene3d.test.ts} (yeni)}`; bu kayıtlar.
- Son doğrulama: bkz. STATUS.md 2026-11-25 girdisi.
- Blokaj notu: Yok. Canlı 3B bulut aktarımı hâlâ TBD (örnek PLY ile çalışıyor).
- Sonraki adım: PR #33 ve bu PR'ın incelemesi; G03 için Gazebo'da "alan seç, tarama başlat" provası (Oğuzhan'ın Gateway survey_area desteğiyle).
