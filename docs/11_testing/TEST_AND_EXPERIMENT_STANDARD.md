# Test and Experiment Standard

## IDs

Use `EXP_NAV_###`, `EXP_SLAM_###`, `EXP_SURVEY_###`, `EXP_GROUND_###`, `EXP_AI_###`, `EXP_GCS_###`, `EXP_FUSION_###`. IDs are never reused.

## Required Record

Date/time, researcher, hypothesis/question, Git commit, branch/dirty state, hardware/host, mode (Fake/Gazebo/Bench/Field), world/environment, dataset version, software/container image, parameters/config, procedure, raw artifact locations, metrics, result, failures, notes and next action.

Hardware, CAD veya digital twin içeren deneylerde ayrıca exact BOM revision, CAD revision, URDF/Xacro revision, simulation fidelity level (`L0`-`L4`), firmware/driver version ve varsa as-built deviation kaydedilir. Donanım yoksa `hardware: none` yazılır; aday parçalar fiziksel donanım gibi raporlanmaz.

## Metrics

- SLAM/localization: map consistency, continuity, pose error where reference exists.
- Navigation: waypoint completion, interventions, collisions, path completion, mission time.
- AI: precision, recall, mAP, FPS/latency, RAM/VRAM, Jetson power mode.
- Ground Station: command delivery success, telemetry continuity, end-to-end latency/reconnect.
- Advanced fusion: calibration reprojection error, visible-point coverage and colorization/visual consistency.
- Survey: requested/reachable/valid-scanned/degraded/unknown/unreachable area, overlap, coverage completeness under declared policy, mission time and keep-out compliance.
- Ground anomaly: event precision/recall on declared inert/synthetic targets, false positive/negative rate, cluster localization error, duplicate rate, latency and uncertainty calibration.

## Reproducibility

Use versioned configs/worlds/datasets; preserve logs/rosbags outside Git per storage policy; record seeds when applicable. A screenshot alone is not an experiment result. “Passed” requires a predefined threshold; otherwise report observation.

Fake, Gazebo ve Physical modları aynı outward contract ve schema sürümünü kullanmalıdır. Kaynak değiştiğinde topic/frame/MQTT alanı değiştirilerek test kolaylaştırılmaz; gerekli sözleşme değişikliği ADR gerektirir. Gazebo davranışı datasheet veya ölçümle eşleştirilmediyse sonuç ilgili fidelity seviyesinin ötesinde fiziksel doğruluk iddiası taşımaz.

Mine-aware experiments record detector/config/normalization/policy version, head geometry/height/speed when known, soil/surface, target inventory/provenance, localization reference, scenario seed and authority status. `scanned_no_indication` is not a ground-truth clear label. Live explosives/mines are prohibited in student-run tests.

## Acceptance Layers

Simulation smoke and command authority are separate gates:

1. [Simulation Smoke Test](SIMULATION_SMOKE_TEST.md): process/world start, one `/clock`, canonical rover spawn, connected/exclusive TF and canonical sensor topics.
2. [Control Chain Acceptance](CONTROL_CHAIN_ACCEPTANCE.md): exact Nav2/teleop -> mux -> smoother -> Collision Monitor ownership, recovery behavior routing and one final `/cmd_vel` publisher.

Passing either gate never implies the other. Neither gate certifies a physical E-stop, hardware limits or field safety.
The publisher-graph subset proves topology only. Motion behavior, obstacle response, recovery actions and stale-sensor fail-safe stopping require scenario tests with valid map/TF/sensor prerequisites and the downstream `rover_vehicle` gate.

## Canonical Integration Scenario

Every 1–2 weeks: Ground Station local-map survey polygon -> validated MQTT command -> Gateway/SurveyArea -> autonomous 3D mapping/coverage -> synthetic or inert indication -> suspected-hazard keep-out/replan -> candidate route/status/anomaly report return. Run first with Fake, then Gazebo, then controlled non-hazardous/inert physical setup after hardware gates.
