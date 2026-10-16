# Mustafa İlker Çınar + Baran Azabağaoğlu — AI/Perception Onboarding

Shared role: dataset, detection/segmentation, fine-tuning, future Jetson deployment and stable perception output. Each task names İlker or Baran as the actual owner. The 2026-10-14 temporary role map was superseded on 2026-10-16; Muhammed Ali is not a project member.

## Mandatory Read Order

Read root AI/project files, System Architecture, canonical Interface v1, `AI_ARCHITECTURE.md`, `GROUND_ANOMALY_PIPELINE.md`, `DATASET_STANDARD.md`, `MINE_AWARE_AREA_SURVEY.md`, role plan, experiment/safety standard, all relevant `compatibility/*.yaml`, then `workspaces/ai_perception/CONTRACT_USAGE.md` and workspace records. Resolve the actual human owner through `people/registry.yaml`: İlker reads `people/mustafa_ilker_cinar/PROFILE.md` + `AI_WORKLOG.md`; Baran reads `people/baran_azabagaoglu/PROFILE.md` + `AI_WORKLOG.md`.

## Environment and Profiles

### Current physical-state gate — read literally

There is currently **no project camera, Jetson, LiDAR or other physical rover hardware**, and no accepted exact BOM. Current mode is `SIMULATION_ONLY`. İlker's/Baran's AI must not say that Oğuzhan has already selected, listed for purchase, ordered or received all hardware. Hardware categories in architecture documents are future interface requirements only. Until Oğuzhan explicitly updates `docs/03_hardware/CURRENT_HARDWARE_STATE.md`, AI/Perception works only with public/synthetic/team-collected data, Gazebo camera output or recorded replay on generic laptop/container tooling.

- Linux host baseline: Ubuntu 24.04.4 LTS; generic AI work runs in the Jammy/Humble AI container.
- İlker profile: domain 42, `ika_ilker`, `ika-dev-ilker`.
- Baran profile: domain 43, `ika_baran`, `ika-dev-baran`.
- Laptop RTX results are desktop baselines only; Jetson ARM64/JetPack results are measured separately.
- No camera or Jetson hardware is currently selected, ordered, received or available. A future hardware phase may ask AI for workload, resolution/FOV/interface and benchmark requirements, but that phase is not evidence of current inventory and no product may be named as selected without canonical BOM state.

İlker copies `compatibility/env/ilker.env.example`; Baran copies `compatibility/env/baran.env.example` to root `.env`. Each runs `bash compatibility/validate_runtime_env.sh .env` before Compose/Dev Container work. Never accept another person's or the shared integration profile automatically.

## Exact ROS Contract

- Consume `/sensors/camera/front/image_raw` as `sensor_msgs/msg/Image`.
- Consume `/sensors/camera/front/camera_info` as `sensor_msgs/msg/CameraInfo`.
- Both use frame `camera_front_optical_frame` and `sensor_stream` QoS.
- Publish `/perception/detections` as `vision_msgs/msg/Detection2DArray` using `state_reliable` QoS.
- For ground survey consume `/sensors/ground_detector/reading` + TF/localization and publish `/perception/ground_anomalies` exactly as `rover_interfaces/msg/GroundAnomalyArray` in frame `map`.
- Gateway—not the perception node—converts detections to `rover/{rover_id}/perception/detections` JSON.
- Gateway representation includes actual model and dataset versions. `TBD` is allowed only before a model is selected, never in a reported benchmark.

Do not use legacy `/ai/*` topics, publish MQTT directly from the model node, add a second camera name, or create custom detection messages without ADR.

Do not call an anomaly a confirmed mine, infer cleared/safe land from no signal, discard raw/normalized evidence, set authority-confirmed states, publish keep-out policy directly or command motors. Oğuzhan's autonomy layer owns hazard policy/replanning; Gateway owns MQTT translation.

## Delivery Order

1. Define immutable visual `dataset_v0.1` and separate `ground_anomaly_dataset_v0.1` provenance/classes/splits.
2. Establish offline visual detection/segmentation baseline and deterministic normalized-reading/filter/clustering baseline.
3. Implement exact `/perception/detections` and `/perception/ground_anomalies` ROS outputs with evidence/version metadata.
4. Measure desktop now; measure a finalized Jetson ONNX/TensorRT stack only after a real board is received, verified and documented.
5. Measure ground-anomaly precision/recall, false positives/negatives, localization error, duplicates and latency in synthetic/replay/inert modes.
6. Only afterward consider VLM/LLM/agentic behavior or optional RGB–LiDAR fusion.

Agents may call only approved high-level actions; no AI component commands motors or bypasses Nav2/safety. vLLM is serving infrastructure, not a model.

## Git Delivery

Each clean İlker/Baran AI session first runs `bash scripts/sync_develop.sh` and creates its own `feature/ai-*` branch. Name the actual human task owner. After benchmark/contract tests and workspace records, integrate/push to `origin/develop`; a local notebook/commit or remote feature branch alone is not shared baseline. AI work never promotes `main`.

## Mandatory End-of-Task Record

Before ending: update AI `ACTIVE_TASK.md`, `STATUS.md`, append `WORKLOG.md`, and write `HANDOFF.md` when camera/Gateway/UI input is needed. Prepend the full task record to the actual owner's personal log: `people/mustafa_ilker_cinar/AI_WORKLOG.md` for İlker or `people/baran_azabagaoglu/AI_WORKLOG.md` for Baran. Do not write to both merely because the role is shared; write both only when both are real task owners, with distinct ownership detail. Record the AI tool separately from the human owner, dataset/model/config versions, changed files, metrics/tests actually run, tests not run, artifacts, Git delivery, unresolved TBDs and next step. Cross-cutting contract changes also update ADR, canonical docs, registries, schemas/examples and tests.
