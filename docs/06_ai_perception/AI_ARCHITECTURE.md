# AI / Perception Architecture

## Delivery Order

1. Detection/segmentation baseline with repeatable metrics.
2. Jetson deployment and ONNX/TensorRT optimization.
3. Stable `vision_msgs`-compatible `/perception/detections`.
4. Optional VLM/LLM/agentic intelligence after core stability.

`vLLM` is inference-serving infrastructure, not a model.

## Inputs and Outputs

Core input is the single front RGB camera. LiDAR is an autonomy sensor; optional late fusion may colorize/enrich points after calibration. Output contract is Interface v1. Model, dataset and config versions accompany measurements/events where the schema supports them.

Mine-aware survey adds a separate core ground-anomaly evidence pipeline: normalized `/sensors/ground_detector/reading` + TF/localization -> versioned filtering/clustering -> `/perception/ground_anomalies`. It may be deterministic or ML-assisted. Anomaly output is a suspected indication, never a confirmed mine; AI may not discard source evidence or set authority-confirmed clear/hazard states.

## Agent Boundary

Allowed conceptual actions: `navigate_to`, `inspect`, `stop`, `return_home`, `capture_image`, `generate_report`. An agent proposes/calls validated high-level actions. It never publishes motor commands, bypasses Nav2/safety, disables E-stop or invents coordinates.

## Deployment

Develop generic models in the laptop AI container; export ONNX; benchmark on the finalized Jetson image; create TensorRT engines on the target-compatible stack. Record FPS, end-to-end latency, RAM/VRAM, temperature and power mode. Do not assume desktop wheels/engines work on Jetson.

