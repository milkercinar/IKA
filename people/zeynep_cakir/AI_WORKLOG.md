# Zeynep Çakır — AI Faaliyet Günlüğü

Newest-first, append-only-by-entry. Yeni kayıt işaretin hemen altına eklenir.

<!-- AI_WORKLOG_ENTRIES_START -->

## 2026-10-18 14:15 +03 — GS-FAKE-001 — Standalone Fake Rover v0.1 develop düzenine taşındı
- Kayıt durumu: PARTIAL (kod ve testler tamam; develop'a merge bekliyor)
- İnsan sahibi: Zeynep Çakır
- İşi yapan: Kodu ve bu kaydın taslağını Zeynep Çakır yazdı. Zeynep kodu satır satır inceledi, contract.py sürüm kontrolünü ve paket import düzeltmelerini kendisi yazdı, tüm çalıştırmaları kendi Mac'inde yaptı.
- Kişinin bu görevdeki rolü: owner
- İstek ve kapsam: Fake Rover v0.1'i yeni develop durumuna göre temiz başlatmak, kontrolleri yapmak ve gerekli değişikliklerle develop'a göndermek. MQTT contract'ı değiştirmek kapsam dışı.
- Başlangıç durumu: develop'ta ros2_ws/src/rover_mock/standalone/ altında yalnız README vardı (pyproject + src + tests düzeni istiyor). Zeynep'in yerel Fake Rover v0.1'i (5 düz dosya) contract_version == "1.0.0" kontrolü yüzünden registry 1.1.0 ile açılmıyordu (Unsupported contract_version: 1.1.0).
- Ayrıntılı yapılanlar:
  - Repo develop'tan temiz klonlandı, feature/ground-station-fake-rover dalı açıldı, .env zeynep şablonundan yeniden oluşturuldu (commit edilmedi).
  - contract.py: registry contract_version yerine payload_schema_version major sürümü kontrol ediliyor.
  - Dosyalar README düzenine taşındı: pyproject.toml (rover-mock, rover-mock-send script'leri, pytest dev grubu), src/rover_mock_gateway/ (paket içi .contract import'u), tests/test_contract.py; eski requirements.txt ve run.sh kaldırıldı.
  - 4 test: registry 12 topic yüklüyor; topic yolları rover/<rover_id>/ ile başlıyor; geçerli navigate komutu şemadan geçiyor; target eksik navigate reddediliyor.
  - Dosya başı kullanım notları ve bir hata mesajı yeni komut adlarına güncellendi.
  - ACTIVE_TASK.md (GS-FAKE-001, ACTIVE), STATUS.md, WORKLOG.md güncellendi.
- Değiştirilen/oluşturulan dosyalar: ros2_ws/src/rover_mock/standalone/pyproject.toml, uv.lock, src/rover_mock_gateway/__init__.py, contract.py, fake_rover.py, send_command.py, tests/test_contract.py; workspaces/ground_station/ACTIVE_TASK.md, STATUS.md, WORKLOG.md; bu dosya.
- Kararlar ve contract etkisi: Contract değişmedi (MQTT registry 1.1.0, payload schemas 1.0.0 yalnızca okunur). Fake Rover 3 komut + 5 dış topic'i kapsar; survey topic'leri uygulanmadı.
- Doğrulama: 2026-10-17/18, Zeynep'in MacBook'u (macOS), Python 3.10.22 (uv), mosquitto 2.1.2 127.0.0.1:1883, ROVER_MODE=fake, ROVER_ID=ika-dev-zeynep: uv run --python 3.10 pytest -q → 4 passed; rover-mock --home 0,0 + rover-mock-send navigate 5 3 → accepted, running, completed (~11 s). Zeynep Çakır bulut kopyasında aynı 4 testi ve navigate + return_home akışını çalıştırdı. Ekip CI kontrolleri (interfaces/tests/validate_*.py, 6/6) Mac ortamında geçti. 2026-10-18 15:40-15:45 macOS: stop (running → cancelled), return_home (completed), aynı message_id ile iki navigate (ikincisi duplicate olarak yok sayıldı).
- Çalıştırılmayanlar: retained/stale/reconnect testleri (README'deki gelecek testler); Gazebo provider; backend/UI/WebSocket.
- Git teslimi: Branch feature/ground-station-fake-rover; develop'a PR açıldı; origin/develop merge commit TBD.
- Handoff ve bağımlılıklar: Yok. Backend/frontend kodunun repodaki yeri için Oğuzhan'dan cevap bekleniyor.
- Açık riskler ve TBD: Fake survey senaryoları yok; uv.lock commit'lenmesi ekip kuralı olarak teyit edilmedi; macOS büyük/küçük harf çakışan ROVER_COMMUNICATION_INTERFACE_V1.md bilerek commit dışı bırakıldı.
- Sonraki adım: PR merge olunca native backend (FastAPI + tek RoverTransport) görevini aç.
