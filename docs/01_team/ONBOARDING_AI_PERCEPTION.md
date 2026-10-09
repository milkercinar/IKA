# Mustafa İlker Çınar + Baran Azabağaoğlu — AI/Perception Onboarding

Shared role: dataset, detection/segmentation, fine-tuning, Jetson deployment and stable perception output. Each task names İlker or Baran as the actual owner.

## Mandatory Read Order

Read root AI/project files, System Architecture, canonical Interface v1, `AI_ARCHITECTURE.md`, `DATASET_STANDARD.md`, experiment standard, all relevant `compatibility/*.yaml`, then `workspaces/ai_perception/CONTRACT_USAGE.md` and workspace records. Resolve the actual human owner through `people/registry.yaml`: İlker reads `people/mustafa_ilker_cinar/PROFILE.md` + `AI_WORKLOG.md`; Baran reads `people/baran_azabagaoglu/PROFILE.md` + `AI_WORKLOG.md`.

## Environment and Profiles

- Linux host baseline: Ubuntu 24.04.4 LTS; generic AI work runs in the Jammy/Humble AI container.
- İlker profile: domain 42, `ika_ilker`, `ika-dev-ilker`.
- Baran profile: domain 43, `ika_baran`, `ika-dev-baran`.
- Laptop RTX results are desktop baselines only; Jetson ARM64/JetPack results are measured separately.
- No camera or Jetson hardware is currently selected/available. AI supplies workload, resolution/FOV/interface and benchmark requirements to H0-H2 hardware review; it does not name a product as selected without the BOM decision.

İlker copies `compatibility/env/ilker.env.example`; Baran copies `compatibility/env/baran.env.example` to root `.env`. Each runs `bash compatibility/validate_runtime_env.sh .env` before Compose/Dev Container work. Never accept an automatically selected Oğuzhan or shared integration profile.

## Exact ROS Contract

- Consume `/sensors/camera/front/image_raw` as `sensor_msgs/msg/Image`.
- Consume `/sensors/camera/front/camera_info` as `sensor_msgs/msg/CameraInfo`.
- Both use frame `camera_front_optical_frame` and `sensor_stream` QoS.
- Publish `/perception/detections` as `vision_msgs/msg/Detection2DArray` using `state_reliable` QoS.
- Gateway—not the perception node—converts detections to `rover/{rover_id}/perception/detections` JSON.
- Gateway representation includes actual model and dataset versions. `TBD` is allowed only before a model is selected, never in a reported benchmark.

Do not use legacy `/ai/*` topics, publish MQTT directly from the model node, add a second camera name, or create custom detection messages without ADR.

## Delivery Order

1. Define immutable `dataset_v0.1` provenance/classes/splits.
2. Establish offline pretrained detection/segmentation baseline.
3. Implement exact ROS adapter and schema-compatible Gateway metadata.
4. Measure desktop, then finalized Jetson ONNX/TensorRT stack.
5. Only afterward consider VLM/LLM/agentic behavior or optional RGB–LiDAR fusion.

Agents may call only approved high-level actions; no AI component commands motors or bypasses Nav2/safety. vLLM is serving infrastructure, not a model.

## Git Delivery

Each clean İlker/Baran AI session first runs `bash scripts/sync_develop.sh` and creates its own `feature/ai-*` branch. Name the actual human task owner. After benchmark/contract tests and workspace records, integrate/push to `origin/develop`; a local notebook/commit or remote feature branch alone is not shared baseline. AI work never promotes `main`.

## Mandatory End-of-Task Record

Before ending: update AI `ACTIVE_TASK.md`, `STATUS.md`, append `WORKLOG.md`, and write `HANDOFF.md` when camera/Gateway/UI input is needed. Prepend the full task record to the actual owner's personal log: `people/mustafa_ilker_cinar/AI_WORKLOG.md` for İlker or `people/baran_azabagaoglu/AI_WORKLOG.md` for Baran. Do not write to both merely because the role is shared; write both only when both are real task owners, with distinct ownership detail. Record the AI tool separately from the human owner, dataset/model/config versions, changed files, metrics/tests actually run, tests not run, artifacts, Git delivery, unresolved TBDs and next step. Cross-cutting contract changes also update ADR, canonical docs, registries, schemas/examples and tests.
