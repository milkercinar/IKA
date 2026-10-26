# Zeynep Çakır — AI Faaliyet Günlüğü

Newest-first, append-only-by-entry. Yeni kayıt işaretin hemen altına eklenir.

<!-- AI_WORKLOG_ENTRIES_START -->

## 2026-10-26 — GS-PR2-INTEGRATION-017 — PR #2 review ve Ground kod yerleşimi bildirimi

- Kayıt durumu: COMPLETED review/integration; Zeynep'in sonraki uygulama işleri ayrı
- İnsan sahibi: Oğuzhan Elmas (review/entegrasyon isteği); bu kayıt Zeynep Çakır'ın Ground ürün alanına teslim bilgisidir, Zeynep'in yeni uygulama yaptığı iddiası değildir.
- İşi yapan: Oğuzhan Elmas Oğuzhan adına; alttaki `GS-FAKE-001` kaynak uygulaması Zeynep ve Oğuzhan Elmas tarafından yapıldı, commitleri korunur.
- Kişinin bu görevdeki rolü: Zeynep Ground Station'ın tek teknik sahibi ve sonraki backend/Frontend/survey task'larının alıcısıdır; bu 26 Ekim entegrasyonunu şahsen yaptığı iddia edilmez.
- İstek ve kapsam: Zeynep'in 18 Ekim PR sorularına repo kararıyla cevap vermek; açık PR #2'yi güncel develop'a uyarlayıp test etmek ve kişi/teknik hafızasına doğru sınırları geçirmek.
- Başlangıç durumu: PR #2 OPEN/CONFLICTING idi; v0.1 kodu yalnız feature branch'te, backend/frontend ürün klasörü kararsız ve `uv.lock` ekip kararı açık. Current hardware state 25 Ekim'de kısmi platform `reported_present_unverified` oldu; fiziksel Gateway yok.
- Ayrıntılı yapılanlar: Zeynep/Oğuzhan Elmas kaynak commitleri geçmişi korunarak entegrasyon dalına alındı. STATUS conflict'i ve kaybolmaya aday 16 Ekim Ground survey WORKLOG tarihi korundu; 18 Ekim v0.1 kanıtı ayrı girdide kaldı. Backend `ground_station/backend/`, UI `ground_station/frontend/`, Fake Rover ayrı `ros2_ws/src/rover_mock/standalone/` olarak dosyalara işlendi. Standalone `uv.lock` committed kalır; gelecekte backend kendi lock'unu alır. Oğuzhan Elmas unsupported-topic guard ve retained/dedupe/stop/return-home/unknown-topic testlerini ekledi.
- Değiştirilen/oluşturulan dosyalar: `ground_station/` README iskeleti, `ros2_ws/src/rover_mock/standalone/` PR kodu/README/testleri, ilgili GCS/repository/onboarding docs, Ground/shared workspace kayıtları ve kişi günlüğü.
- Kararlar ve contract etkisi: Frozen ROS 1.3.0/MQTT registry 1.1.0/payload schema 1.0.0 değişmedi; dosya yerleşimi/lock kararı ADR gerektiren bir wire değişimi değildir. v0.1 yalnız navigate/stop/return-home + 5 outward topic; survey/anomaly/route ve tam Fake/Gazebo parity hâlâ açık.
- Doğrulama: Zeynep'in eski Mac broker testi tarihsel kaydında korunur. Oğuzhan Elmas bu oturumda Ubuntu locked CPython 3.10.21 `uv lock --check`, 9/9 pytest ve iki CLI smoke testini çalıştırdı. İlk pytest host Jazzy plugin sızıntısıyla başarısız; izole tekrar geçti. Genel schema/repo/ROS/team/person/hardware validatorları geçti.
- Çalıştırılmayanlar: Bu oturumda Zeynep'in Mac'inde test, canlı broker, backend/UI/WebSocket, survey, Gazebo/Physical provider switch.
- Git teslimi: Zeynep'in `3bc8f41`, `1e5c46b`, `dd4c8b7` kaynak commitleri rewrite edilmeden `1a14dc2` merge commit'ine alındı ve `origin/develop`a gönderildi. PR #2 GitHub'da MERGED; feature/develop CI `40368381500`/`40368502295` başarılı. Bu kapanış kaydı takip commit'iyle gönderilir; `main` değişmez.
- Handoff ve bağımlılıklar: Sonraki Zeynep AI sohbeti `ground_station/README.md`, onboarding, `CONTRACT_USAGE.md`, Fake Rover architecture ve canonical Interface v1'i okur. Backend/Frontend implementasyonu ayrı feature görevlerinde; survey Fake senaryoları ayrı kabul kapısı. Her iş sonunda bu kişisel günlük güncellenir.
- Açık riskler ve TBD: Backend henüz yok; full survey/fault/broker/Gazebo parity yok, 3D map transport/video/db seçimi ve physical Gateway kabulü TBD.
- Sonraki adım: `origin/develop`dan temiz sync sonrası Zeynep `feature/ground-station-backend-*` task'ını açıp tek RoverTransport ve schema-valid Fake broker akışını uygular.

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
