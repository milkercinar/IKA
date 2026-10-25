# Status - Rover Core

Son güncelleme: 2026-10-25

- Ana sorumlu: Oğuzhan Elmas
- Genel durum: SAFE_COMMAND_GRAPH_HARDENED_PHYSICAL_GATE_BLOCKED
- Güncel aşama: `SIMULATION_PRIMARY_PHYSICAL_PREINTEGRATION`. ROS contract 1.3.0 adds core front-camera colorized 3D output while preserving survey/command graph; R2 digital twin remains next. Partial platform is reported-present/unverified, not motion-ready.
- Tamamlanan: Role onboarding, exact ROS/TF/QoS/MQTT matrix, exclusive TF ownership, SLAM Toolbox 2D baseline, custom Humble safe-navigation launch, simulation-only mux/Collision Monitor config, namespace fail-fast guard, namespace-aware publisher checker, CycloneDDS multi-process participant capacity guard, reproducible stale-scan fail-open diagnostic, target sim image/scaffold build and headless empty-world test.
- Devam eden: Kayıtlı Rover Core implementation task yok. Full recovery/teleop/stale-input acceptance is an OPEN shared handoff waiting for canonical map/TF/scan and `rover_vehicle` freshness-gate prerequisites.
- Sıradaki: MVP R2; ardından sensors, vehicle/localization, core 3D/colorized map + 2.5D products, safety chain, survey and Gateway. H1 physical pre-integration runs as a separate evidence-gated track without delaying Fake/Gazebo contracts.
- Engeller: Exact reported-present identities, sensor/detector/network selections, driver/encoder protocols, 3D stack, detector performance, physical transforms/limits and interlock values TBD; physical motion waits for keyed control/contactor/fuses/E-stop/charge interlock plus Nisa acceptance.
- Son doğrulama: Target Humble build passed. `namespace:=forbidden` failed fast; shared CycloneDDS config supported the complete multi-process graph; checker observed all expected publishers in namespace `/` and exactly one final `/cmd_vel` publisher (`collision_monitor`). The selected Humble binary ignored a stale scan and passed nonzero velocity, confirming that the pending downstream vehicle interlock is mandatory. Canonical rover motion and physical test not run.

Not: Oğuzhan Elmas documentation/setup work does not mean Oğuzhan completed the technical implementation.
