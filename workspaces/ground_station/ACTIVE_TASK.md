# Aktif Görev - Ground Station

Status: ACTIVE

- Son güncelleme: 2026-10-18
- Ana sorumlu: Zeynep Çakır
- Görev sahibi: Zeynep Çakır
- Çalışan AI/kişi: Zeynep Çakır (AI aracı); Zeynep eksik kısımları inceleyip test ediyor
- Görev kimliği: GS-FAKE-001
- Amaç: Standalone Fake Rover v0.1'i (navigate, stop, return_home) README'deki düzene taşıyıp testleriyle develop'a eklemek
- Ortak bileşen: ros2_ws/src/rover_mock/standalone/ (MQTT sözleşmesi yalnızca okunur, değiştirilmez)
- Planlanan dosyalar: ros2_ws/src/rover_mock/standalone/{pyproject.toml, src/rover_mock_gateway/, tests/}; workspaces/ground_station/{ACTIVE_TASK,STATUS,WORKLOG}.md; people/zeynep_cakir/AI_WORKLOG.md
- Mevcut kontrol noktası: Fake Rover v0.1 README düzenine taşındı (pyproject.toml, src/rover_mock_gateway/, tests/); 4 contract testi eklendi; kayıtlar güncellendi; feature branch push edilip develop'a PR açılıyor.
- Son doğrulama: 2026-10-18 macOS, Python 3.10.22 (uv), mosquitto 2.1.2 127.0.0.1:1883, ROVER_MODE=fake: uv run --python 3.10 pytest -q → 4 passed; rover-mock + rover-mock-send navigate 5 3 → accepted, running, completed.
- Sonraki adım: PR review + CI yeşil → develop'a merge; merge commit'i WORKLOG ve AI_WORKLOG'a yaz, ACTIVE_TASK'ı DONE yap.
- Çakışma kontrolü: Diğer ACTIVE_TASK dosyalarında rover_mock sahiplenilmemiş (2026-10-17)