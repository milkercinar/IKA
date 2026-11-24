# Aktif Görev - Rover Core

Status: IN_PROGRESS (R16 negatif engel dilimi `origin/develop`a teslimde; eğim/dağ/devrilme bekçisi `feature/r16-slopes-wip`'te sürüyor)

- Son güncelleme: 2026-11-25
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; Oğuzhan'ın talimatıyla ("tamam hadi yap o zaman. benden unay istemene gerek yok bunun için. yarın sabaha kadar geliştir ve testler yap.")
- Görev kimliği: `R16-NEGATIVE-OBSTACLES-060` (önceki `R11-GATEWAY-DETECTIONS-059`, `origin/develop` `c920a0e`)
- Branch: `feature/r16-negative-obstacles` (kod `fa07973`)
- Amaç: Zorlu arazide çukur, hendek ve uçurum gibi negatif engellere hiç girmemek; bunun için konum ve harita zincirini zorlu arazide sağlamlaştırmak.
- Ortak bileşen:
  - `rover_simulation` (zorlu arazi dünyası üreticisi, manifest);
  - `rover_navigation` (`map_projection`, `terrain_hazards`, `lio_map_bridge`, `lio_mapping.launch.py`);
  - `rover_vehicle` (ileri harita kapısı);
  - `rover_bringup` (`sim.launch.py` `z`, `test_sim_terrain_negative.py`, kabul betiği `terrain`);
  - DECISIONS (iki ADR).

  ROS/MQTT sözleşmesi değişmedi.
- Mevcut kontrol noktası: EXP_TERRAIN_002 3/3; `run_sim_acceptance.sh all` 19/19 (aynı kod).
- Son doğrulama: doğrulayıcılar ve yerel CI (teslim öncesi).
- Sahip incelemesi / kararlar açık: ADR "R16 Zorlu Arazide Konum ve Harita Düzeltmeleri" ve GLIM `NAIVE` ADR'si; `sim-v0.1` aday (`c78ba95`); mekanik palet/merdiven girdileri; Zeynep/İlker handoff'ları; host saati.
- Sonraki adım: EXP_TERRAIN_003 eğim parkuru (`feature/r16-slopes-wip`).
- Çakışma kontrolü: `origin/develop` commit öncesi yeniden kontrol edildi (aşağıdaki teslim).
