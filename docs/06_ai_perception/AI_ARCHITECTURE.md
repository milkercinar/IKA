# AI / Perception Architecture

TURAN'ın çoklu RGB/panorama ve geniş renkli 3B harita ürün hedefi [sensör tasarımı](../03_hardware/TURAN_SENSOR_AND_GNSS_DESIGN.md) içindedir. Mevcut tek ön kamera ve `/perception/lidar/colorized_points` minimum contract korunur; kamera çoğaltma/ROS frame'leri ADR ve ölçülen Jetson/FoV/kalibrasyon bütçesine bağlıdır. İlker+Baran AI/Perception sahibidir; Oğuzhan SLAM/Nav2, Zeynep operatör video/harita deneyimi sahibidir. Panorama stitching algılama modeli değildir ve henüz uygulanmamıştır.

## Delivery Order

1. Detection/segmentation baseline with repeatable metrics.
2. Stable `vision_msgs`-compatible `/perception/detections`.
3. Minimum front-camera RGB–LiDAR colorization on `/perception/lidar/colorized_points`.
4. Jetson deployment and ONNX/TensorRT optimization after target stack verification.
5. Optional VLM/LLM/agentic intelligence and multi-camera/semantic fusion after core stability.

`vLLM` is inference-serving infrastructure, not a model.

## Inputs and Outputs

Core visual input is the minimum front RGB camera. LiDAR remains authoritative for mapping; calibrated time/TF projection attaches RGB to visible mapped points and publishes the core colorized cloud. Points outside the front frustum may remain uncolored. Extra camera coverage and semantic enrichment are advanced/ADR-gated. Output contract is Interface v1. Model, dataset, calibration and config versions accompany measurements/events.

Mine-aware survey adds a separate core ground-anomaly evidence pipeline: normalized `/sensors/ground_detector/reading` + TF/localization -> versioned filtering/clustering -> `/perception/ground_anomalies`. It may be deterministic or ML-assisted. Anomaly output is a suspected indication, never a confirmed mine; AI may not discard source evidence or set authority-confirmed clear/hazard states.

## Agent Boundary

Allowed conceptual actions: `navigate_to`, `inspect`, `stop`, `return_home`, `capture_image`, `generate_report`. An agent proposes/calls validated high-level actions. It never publishes motor commands, bypasses Nav2/safety, disables E-stop or invents coordinates.

## Deployment

Develop generic models in the laptop AI container; export ONNX; benchmark on the finalized Jetson image; create TensorRT engines on the target-compatible stack. The reported-present Orin NX is not a deployment target until carrier/JetPack/storage/cooling/power are verified. Record FPS, end-to-end latency, RAM/VRAM, temperature and power mode. Do not assume desktop wheels/engines work on Jetson.

