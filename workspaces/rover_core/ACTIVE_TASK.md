# Aktif Görev - Rover Core

Status: DONE

- Son güncelleme: 2026-10-09
- Ana sorumlu: Oğuzhan
- Görev sahibi: Oğuzhan Elmas
- Çalışan AI/kişi: Oğuzhan Elmas; kullanıcı talebiyle
- Görev kimliği: NAV2-SAFETY-HARDENING-005
- Amaç: Mutlak canonical topic'lerle uyumsuz launch namespace argümanını kaldırmak; Humble Collision Monitor stale-LiDAR fail-open davranışını açık bir downstream fail-safe kapısına bağlamak; graph testinin sınırını netleştirmek.
- Ortak bileşen: `rover_navigation`, `rover_vehicle`, ROS contract 1.1.1, control acceptance and safety records.
- Planlanan dosyalar: Safe launch/checker, compatibility registries, interface/autonomy/safety/testing docs, ADR ve workspace/project kayıtları.
- Mevcut kontrol noktası: ROS contract 1.1.1, global-topic/no-namespace policy, non-empty namespace fail-fast guard, namespace-aware graph checker and reproducible Humble stale-scan fail-open diagnostic implemented on the feature branch. Shared CycloneDDS participant capacity is explicit and CI-guarded. Empty malformed archive tree removed.
- Son doğrulama: Repository/contract validation and target Humble build passed; `namespace:=forbidden` was rejected; with `MaxAutoParticipantIndex=32`, all command publishers were observed in namespace `/`; stale LiDAR was ignored and nonzero `x=0.2`, `z=0.1` passed through, confirming the documented downstream-interlock requirement.
- Sonraki adım: Implement canonical minimum digital twin and `rover_vehicle` command/LiDAR freshness gate; then run motion/recovery/teleop/stale-input acceptance. Physical movement remains blocked meanwhile.
- Çakışma kontrolü: Diğer teknik workspace görevleri IDLE; önceki shared task DONE. Mevcut kullanıcı değişiklikleri korunacak.
