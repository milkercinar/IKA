# Aktif Görev - Ground Station

2026-11-04 Git kanıtı düzeltmesi (Oğuzhan/Zeynep Çakır): `GS-FAKE-002` PR #10 `c998a41` ile `develop`a birleşti. Aşağıdaki `IN_REVIEW` alanı 2026-11-01 merge öncesi kesittir. Yeni Ground görevi açılmadan mevcut task kapatma/sonraki survey backend-UI kabulü Zeynep tarafından kendi kaydında yapılmalıdır; bu düzeltme Zeynep'in test/uygulama atfını değiştirmez.


Status: IN_REVIEW

- Son güncelleme: 2026-11-01
- Ana sorumlu: Zeynep Çakır
- Görev sahibi: Zeynep Çakır
- Çalışan AI/kişi: Zeynep Çakır (AI aracı; kodu ve testleri yazdı, bulutta denedi). Zeynep dosyaları kendi Mac'inde ekledi, kodu Zeynep Çakır ile parça parça inceledi (ızgara/alan, şerit rota, yasak bölge, rover bağlantısı), testleri ve canlı broker denemelerini kendisi çalıştırdı.
- Görev kimliği: GS-FAKE-002
- Branch: `feature/ground-station-fake-survey` (origin/develop'tan; kod commit'i `59a24f2`)
- Amaç: Standalone Fake Rover'a `command/survey_area` desteği ve deterministik tarama senaryoları eklemek; `mission/survey_status`, `navigation/survey_route`, `perception/ground_anomalies` çıktıları şemaya uygun yayınlanır.
- Ortak bileşen: MQTT sözleşmesi (`compatibility/mqtt_contract.yaml`, `interfaces/schemas/`) yalnızca okunur, değiştirilmez
- Planlanan dosyalar: `ros2_ws/src/rover_mock/standalone/{README.md, src/rover_mock_gateway/{survey,fake_rover,send_command}.py, tests/test_survey.py}`; `workspaces/ground_station/{ACTIVE_TASK,STATUS,WORKLOG,HANDOFF}.md`; `people/zeynep_cakir/AI_WORKLOG.md`
- Sonuç: Fake Rover v0.2. Senaryolar `--scenario no_indication|repeated_anomaly|unreachable_island` ve `--seed` ile process başlatılırken seçilir (Ground Station göndermez). Degraded scan, konum kaybı, gürültülü/tekrar okuma ve kopma senaryoları bu görevde yok.
- Son doğrulama: 2026-11-01 macOS, 16/16 pytest; canlı mosquitto ile `repeated_anomaly` (tek `anomaly-0001`, observation_count 22) ve `unreachable_island` (reachable 82 / unreachable 14 m², completed) denendi.
- Sonraki adım: PR incelemesi ve develop'a merge; sonra backend/frontend survey dilimi (poligon çizme, `survey_area` route'u, katmanlar).
- Çakışma kontrolü: Yalnız Ground Station'ın `rover_mock/standalone` provider'ı ve kendi kayıtları değişti; backend/frontend'e dokunulmadı.
