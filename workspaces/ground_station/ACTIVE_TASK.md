# Aktif Görev - Ground Station

Status: IN_REVIEW

- Son güncelleme: 2026-11-07
- Ana sorumlu: Zeynep Çakır
- Görev sahibi: Zeynep Çakır
- Çalışan AI/kişi: Zeynep Çakır (AI aracı; kodu, testleri ve kayıt taslaklarını yazdı, önce bulutta denedi). Zeynep dosyaları kendi Mac'ine ekledi, testleri ve canlı denemeyi kendisi çalıştırdı.
- Görev kimliği: GS-SURVEY-UI-001 (deadline W03)
- Branch: `feature/ground-station-survey-ui` (origin/develop `72419ae` üzerinden; sonra güncel develop birleştirildi)
- Amaç: 2B haritada poligon çizip `command/survey_area` göndermek; tarama durumu, plan rota, geçilen şerit, şüpheli ve belirsiz noktaları ayrı katmanlarda göstermek; RTK/WGS84 kalitesini "bilinmiyor" olarak dürüstçe göstermek.
- Ortak bileşen: MQTT sözleşmesi (registry 1.1.0, payload 1.0.0) yalnızca okunur, değiştirilmedi.
- Değişen dosyalar: `ground_station/backend/{src/gs_backend/main.py, tests/test_api.py, README.md}`; `ground_station/frontend/{README.md, src/{types,api,survey,gnss,roverState,App,MapView,MissionPanel,StatusPanel,SurveyPanel,styles}.*, src/*.test.ts}`; bu kayıtlar.
- Son doğrulama: 2026-11-04 macOS: backend 24 passed + 1 skipped (broker ile 25), frontend 20 passed, `npm run build` temiz; canlı tarama completed.
- Blokaj notu: Survey JSON gerçek Gateway yerine Fake Rover'a gidiyor; `rover_gateway` Oğuzhan'ın W06 işi. Aynı MQTT sözleşmesi kullanıldığı için Gateway gelince ekran/backend değişmez. RTK fix alanı sözleşmede yok (Oğuzhan'a soruldu).
- Sonraki adım: PR incelemesi ve develop'a merge; W04 (Fake -> Gazebo geçiş kanıtı, `GS-SIM-BRIDGE-001`).
