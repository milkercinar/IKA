# ROS 2 Outputs for AI

Canonical core output:

- `/perception/detections`: `vision_msgs/msg/Detection2DArray`.
- `/perception/scene_report`: optional custom output only after ADR.
- `/perception/lidar/colorized_points`: optional advanced fusion output.

Old `/ai/*` names are superseded and must not be used. Model/dataset/config versions are recorded in experiment/model metadata and Gateway events where the schema defines them. See Interface v1.

