# Status - Rover Core

Son güncelleme: 2026-10-16

- Ana sorumlu: Oğuzhan Elmas
- Genel durum: SAFE_COMMAND_GRAPH_HARDENED_PHYSICAL_GATE_BLOCKED
- Güncel aşama: SIMULATION_ONLY. ROS contract 1.2.0 adds core 3D map and mine-aware survey interfaces while preserving the validated command graph; R2 digital twin is next. Hardware selection/receipt is not an active or completed implementation claim.
- Tamamlanan: Role onboarding, exact ROS/TF/QoS/MQTT matrix, exclusive TF ownership, SLAM Toolbox 2D baseline, custom Humble safe-navigation launch, simulation-only mux/Collision Monitor config, namespace fail-fast guard, namespace-aware publisher checker, CycloneDDS multi-process participant capacity guard, reproducible stale-scan fail-open diagnostic, target sim image/scaffold build and headless empty-world test.
- Devam eden: Kayıtlı Rover Core implementation task yok. Full recovery/teleop/stale-input acceptance is an OPEN shared handoff waiting for canonical map/TF/scan and `rover_vehicle` freshness-gate prerequisites.
- Sıradaki: MVP planında R2; ardından detector dahil sensors, vehicle/localization, core 3D map + 2.5D products, safety chain, synthetic survey/coverage/anomaly keep-out/replan and Gateway. Hardware selection (H1) Oğuzhan açıkça açana kadar GATED.
- Engeller: Exact sensor/ground-detector/motor-driver/encoder models, 3D stack choice, detector swath/height/performance, physical transforms/limits and interlock timeout values TBD; physical motion also waits for Nisa's electrical review and physical E-stop acceptance.
- Son doğrulama: Target Humble build passed. `namespace:=forbidden` failed fast; shared CycloneDDS config supported the complete multi-process graph; checker observed all expected publishers in namespace `/` and exactly one final `/cmd_vel` publisher (`collision_monitor`). The selected Humble binary ignored a stale scan and passed nonzero velocity, confirming that the pending downstream vehicle interlock is mandatory. Canonical rover motion and physical test not run.

Not: Oğuzhan Elmas documentation/setup work does not mean Oğuzhan completed the technical implementation.
