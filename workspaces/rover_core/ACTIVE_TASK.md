# Aktif Görev - Rover Core

Status: IN_PROGRESS (R11 Gateway tespit bağlantısı `origin/develop`a teslimde; R16 zorlu arazi ayrı dalda sürüyor)

- Son güncelleme: 2026-11-24
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın ilettiği İlker isteğiyle ("tamam sen devam et")
- Görev kimliği: `R11-GATEWAY-DETECTIONS-059` (önceki `R16-DOCS-058`, `origin/develop` `05ae715`)
- Branch: `feature/r11-gateway-detections` (PR #36 birleştirildi)
- Amaç: İlker'in çeviri fonksiyonunu Gateway'e bağlamak (abonelik, `camera_info`, dedektör parametreleri, hız sınırı, açma/kapama) ve Gazebo uçtan uca testi.
- Ortak bileşen: `rover_gateway` (`telemetry_node.py`, `launch/telemetry.launch.py`, `package.xml`, README, `test/test_gateway_detections.py`), `rover_bringup` (`test_sim_gateway_detections.py`, CMake), `scripts/run_sim_acceptance.sh` (GATEWAY paketi). MQTT 1.1.0 / payload 1.0.0 değişmedi.
- Mevcut kontrol noktası: birim 53 test 3/3; EXP_GATEWAY_004 3/3; ikinci tam kabul `c78ba95` 18/18 (EXP_RELEASE_002).
- Son doğrulama: doğrulayıcılar ve yerel CI (teslim öncesi).
- Sahip incelemesi / kararlar açık: `sim-v0.1` aday (`c78ba95` önerisi); GLIM `NAIVE` ADR incelemesi; mekanik değerler (R16); Zeynep handoff'ları; host saati.
- Sonraki adım: R16 harita/araç kuralları ve zorlu arazi dünyası simülasyon testleri (`feature/r16-terrain-physics`).
- Çakışma kontrolü: `origin/develop` commit öncesi yeniden kontrol edildi (aşağıdaki teslim).
