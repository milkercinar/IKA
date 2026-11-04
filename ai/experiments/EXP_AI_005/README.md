# EXP_AI_005 — Detection node on the live Gazebo front camera, newest-frame policy

## Deney Başlığı

First live run of `/perception/detections` (RF-DETR-N ONNX, CPU) against the canonical Gazebo front camera, and a replay comparison of the I4 queued node with the I5 newest-frame policy (MVP I5 first slice, task `AI-SIMLIVE-001`).

## Hipotez / Soru

1. Does the node consume the Gazebo `/sensors/camera/front/image_raw` and publish `/perception/detections` with the contract type, frame and QoS under simulation time?
2. When the camera is faster than CPU inference, does processing only the newest frame reduce the age of the image a detection describes, compared with the I4 node that works through queued frames?

No acceptance threshold was set beforehand for image age or rate; they are reported observations.

## Ortam

- Experiment ID: `EXP_AI_005`
- Tarih: 2026-11-04
- Mod: Gazebo (live part) and replay without a simulator (comparison part). No Fake/Bench/Field run.
- Araştırmacı: Mustafa İlker Çınar (owner); executed by ekip
- Git: node code `0a8a678` on `feature/ai-i5-gazebo-live`, based on `origin/develop` `26ba4de` (ROS contract 1.4.0; camera/detections entries unchanged from 1.3.0). I4 comparison node: `scripts/detection_node.py` at `26ba4de`.
- Containers: `ika-dev-ai` `sha256:78d93752f309…` (node, probes); `ika-dev-sim` `sha256:50cc5dcf9667…` (Gazebo Fortress, `ros2 launch rover_bringup sim.launch.py headless:=true`, profile `ilker`, `ROVER_MODE=gazebo`). Same `ROS_DOMAIN_ID`, Compose network, CycloneDDS config.
- Model: `rfdetr-nano.onnx` sha256 `06b14d3e…356698c` (EXP_AI_004), `model_version` `rfdetr-nano-coco-zeroshot-onnx-fp32-v0.1`, `dataset_version` `dataset_v0.1`, `score_threshold` 0.5.

## Kullanılan Donanım/Yazılım

- Fiziksel hardware: none (the owner-reported Jetson Orin NX is unverified and was not used).
- Host: İlker's laptop, Ubuntu 24.04.4, i7-11800H (16 logical CPUs), RTX 3050 Ti Laptop 4 GB. Gazebo rendered on the NVIDIA GPU; inference ran on CPU (onnxruntime CPU provider). Simulator and node shared the CPU.
- Simulated camera: 1280×720, 15 Hz, 90° HFOV — simulation-only values from `config/simulation/sensor_models.yaml`, not a physical camera.

## Prosedür

Newest-frame policy (`rover_perception/latest_frame.py`): the subscription callback stores only the newest image; a worker thread runs inference on it; an image replaced before processing is dropped and counted.

1. Live: start the simulator, then in `ika-dev-ai` `ros2 launch rover_perception detections.launch.py use_sim_time:=true`; a probe node (sim time) subscribes to the camera and detections for 60 s and records rates, image age at receipt (sim clock), classes and six sample frames. Then SIGINT to the launch process group (as a terminal Ctrl+C) and check the exit.
2. Replay comparison (simulator stopped): 30 `dataset_v0.1` test images resized to 1280×720, published at 15 Hz with `sensor_stream` QoS for 40 s; image age = probe clock at receipt − image stamp. Runs alternated I4, I5, I4, I5 to reduce ordering/thermal bias.

Probe scripts were session-local helpers and are not in Git; raw outputs and sample frames are under `${IKA_DATA_ROOT}/experiments/EXP_AI_005/gazebo_live/`.

## Sonuç

**Live Gazebo (60 s):** one publisher `perception_detector`, `vision_msgs/msg/Detection2DArray`, RELIABLE / VOLATILE / KEEP_LAST 10 (`state_reliable`), frame `camera_front_optical_frame`, `use_sim_time` true, version parameters readable. 427 detection messages (7.1 Hz at the probe) for 483 camera images received by the probe (8.1 Hz); node processing 132.9 ms mean, 85/586 frames dropped as stale (14.5 %), image age 170 ms mean / 224 ms p95 (sim clock). **0 detections**: the canonical world (trees, rocks, boxes, wall, terrain) contains none of the four classes, so this is 0 false positives over 427 frames at threshold 0.5, not a recall result. Ctrl+C: "process has finished cleanly", launch exit 0 after 334 ms.

**Replay 15 Hz (40 s each):**

| Node | output Hz | image age mean | p95 | max | node processing |
| --- | --- | --- | --- | --- | --- |
| I4 queued, run 1 | 11.1 | 407 ms | 482 ms | 544 ms | 89.4 ms |
| I5 newest, run 1 | 10.0 | 136 ms | 177 ms | 223 ms | 99.0 ms, 122/423 dropped |
| I4 queued, run 2 | 10.5 | 416 ms | 493 ms | 565 ms | 92.9 ms |
| I5 newest, run 2 | 9.8 | 137 ms | 185 ms | 240 ms | 100.1 ms, 117/418 dropped |

The newest-frame policy cut mean image age by about 3× (≈ 410 → ≈ 137 ms) at the cost of ≈ 1 Hz fewer outputs; I4 kept up to 5 stale frames queued (`sensor_stream` depth 5).

**Shutdown defect found and fixed:** a terminal Ctrl+C reaches the node twice (process group + `ros2 launch` forwarding). The I4 node (and the first I5 version) died with a `KeyboardInterrupt` traceback inside `destroy_node()`. Fixed in `0a8a678`: repeated SIGINT is ignored during cleanup, and a frame in flight when rclpy shuts the context down ends the worker without a traceback.

## Ölçümler

[metrics_gazebo_live.json](metrics_gazebo_live.json), [metrics_replay_15hz.json](metrics_replay_15hz.json).

## Limitations / Threats to Validity

- No target-class objects in the simulated world: the live run proves the data path, contract and false-positive behaviour on this scene, not detection quality on rendered people/vehicles. Rendered COCO-class objects or synthetic inert markers belong to `dataset_v0.2` (rest of I5).
- CPU inference shared the CPU with Gazebo (live 132.9 ms vs ≈ 90–100 ms in replay). Laptop observation only; not a Jetson figure.
- Probe rates are wall-clock and include the probe's own 1280×720 deserialisation; `ros2 topic hz` showed the camera at 11.4–13.0 Hz with RTF 0.93 (measured with the detector stopped).
- Two replay repetitions per variant; the difference in age is large relative to run-to-run spread, the ≈ 1 Hz rate difference is close to it.

## Sonraki Aksiyon

- I5 second slice: `dataset_v0.2` synthetic inert marker / sim imagery with a documented sim-to-real boundary.
- I6 RGB–LiDAR colorization with Oğuzhan, reusing the newest-frame pattern for the camera side.
