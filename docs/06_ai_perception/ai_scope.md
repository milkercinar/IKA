# AI / Perception Scope

Core work has two bounded streams: front-camera object detection/segmentation and ground-detector reading normalization/filtering/clustering into stable suspected-anomaly evidence. Dataset preparation, repeatable baselines, stable ROS 2 outputs and future Jetson ONNX/TensorRT deployment apply where relevant.

Order is fixed: deterministic/offline baseline -> stable output/evidence -> target optimization -> optional VLM/LLM/agentic layer. İlker/Baran never command motors, suppress raw indication history, declare land safe/cleared or bypass Nav2/keep-out policy. Semantic LiDAR enrichment remains advanced; ground-anomaly evidence is now core. See [GROUND_ANOMALY_PIPELINE.md](GROUND_ANOMALY_PIPELINE.md).

İlker and Baran share the area; each task names its actual owner. Fake/Gazebo/replay/real inputs preserve the same output contract. The temporary 2026-10-14 role map was superseded on 2026-10-16. See AI_ARCHITECTURE.md and DATASET_STANDARD.md.

