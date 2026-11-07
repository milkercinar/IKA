# Aktif Görev - Ground Station

## 2026-11-07 yetki ve durum düzeltmesi (Oğuzhan/Zeynep Çakır, Zeynep'in işi adına başarı iddiası değil)

`GS-SURVEY-UI-001` PR #23 ile `origin/develop`a birleşti (`4721810`); aşağıdaki `IN_REVIEW` alanı merge öncesi tarihsel durumdur. `GS-SIM-BRIDGE-001` Zeynep'in ayrı `feature/gs-sim-bridge` işidir; onun branch/test durumunu kendi sohbeti günceller. RTK quality alanı olmadığı için `bilinmiyor` doğrudur; kaptan teyidi nedeniyle UI işi bloklanmaz. Kısmi kapsama `completed/partial/PARTIAL_UNREACHABLE_SUBAREA` olarak gösterilir. Salt okunur dev köprüsü `ground_station/tools` içinde kalabilir; [karar yetkisi](../../docs/01_team/DECISION_AUTHORITY.md) uyarınca Zeynep PR/test/develop teslimini Oğuzhan onayı olmadan tamamlayabilir. Bu kayıt PR'ı otomatik merge etmez.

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
