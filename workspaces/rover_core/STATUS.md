# Status - Rover Core

Son güncelleme: 2026-11-04

- Ana sorumlu: Oğuzhan Elmas
- Genel durum: SAFE_COMMAND_GRAPH_HARDENED_PHYSICAL_GATE_BLOCKED
- Güncel aşama: `SIMULATION_PRIMARY_PHYSICAL_PREINTEGRATION`. ROS contract 1.4.0 (2026-11-04) gives `map -> odom` to GLIM via `lio_map_bridge`; 1.3.0 added core front-camera colorized 3D output while preserving survey/command graph; R2 world/spawn/clock, R3 sensors/synthetic detector and R4 real tracked drive + `rover_vehicle` watchdog and R5 local EKF (`odom -> base_link`, `/localization/odometry`) DONE (2026-10-28); R6 3D mapping is next. Partial platform is reported-present/unverified, not motion-ready.
- Tamamlanan: Role onboarding, exact ROS/TF/QoS/MQTT matrix, exclusive TF ownership, SLAM Toolbox 2D baseline **design/contract only** (SLAM Toolbox and Nav2 params files do not exist yet; R6/R8), custom Humble safe-navigation launch, simulation-only mux/Collision Monitor config, namespace fail-fast guard, namespace-aware publisher checker, CycloneDDS multi-process participant capacity guard, reproducible stale-scan fail-open diagnostic, target sim image/scaffold build and headless empty-world test.
- Devam eden: Kayıtlı Rover Core implementation task yok; son kod görevi `SIM-MANUAL-CHECKS-023` DONE (2026-10-29). 2026-11-04 MVP planına TURAN T hattı eklendi; R sırası değişmedi. 2026-10-28 `deadlines.pdf` Otonom W01-W14 hedefleri MVP planıyla eşlendi; bu yalnız planlama, R2 smoke kanıtı değil. Full recovery/teleop/stale-input acceptance OPEN shared handoff olarak canonical map/TF/scan ve `rover_vehicle` freshness-gate önkoşullarını bekliyor.
- Güncel (2026-11-04): R6 IN_PROGRESS — ilk dilim (as-is zarf, Airy 96 aday LiDAR, GLIM'li sim imajı) teslim; GLIM entegrasyonu ve haritalama ADR'si açık.
- Sıradaki: MVP R6 3B haritalama + `map -> odom` (R2-R5 DONE: `rover_bringup/sim.launch.py`, sensörler, sentetik dedektör, gerçek palet fiziği, `rover_vehicle`, lokal EKF, 62 test); ardından R7-R8 safety/Nav2, R13-R14 survey/keep-out, R9/R15/R10-R12 Gateway/renkli bulut/tam sim. H1 fiziksel kanıt hattı paralel; H2-H4 Ocak işleri gated.
- Engeller: Exact reported-present identities, sensor/detector/network selections, driver/encoder protocols, 3D stack, detector performance, physical transforms/limits and interlock values TBD; physical motion waits for keyed control/contactor/fuses/E-stop/charge interlock plus Nisa acceptance.
- Son doğrulama: Target Humble build passed. `namespace:=forbidden` failed fast; shared CycloneDDS config supported the complete multi-process graph; checker observed all expected publishers in namespace `/` and exactly one final `/cmd_vel` publisher (`collision_monitor`). The selected Humble binary ignored a stale scan and passed nonzero velocity, confirming that the pending downstream vehicle interlock is mandatory. Canonical rover motion and physical test not run.

Not: Oğuzhan Elmas documentation/setup work does not mean Oğuzhan completed the technical implementation.
