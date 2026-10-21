# ai/ — AI/Perception Product Area

Shared, reviewed AI/Perception artifacts that are not ROS packages. ROS nodes live in `ros2_ws/src/rover_perception`; task records live in `workspaces/ai_perception/`.

| Path | Content |
| --- | --- |
| `datasets/<version>/` | Versioned dataset definitions per [DATASET_STANDARD.md](../docs/06_ai_perception/DATASET_STANDARD.md): README, `metadata/`, `splits/`, build config. |
| `datasets/tools/` | Dataset build and validation scripts. |

Large data (images, annotated JSON, weights) never goes into Git. It lives under `${IKA_DATA_ROOT:-~/ika_data}` on each machine; the shared team storage location is TBD.

Owners: Mustafa İlker Çınar (visual track) and Baran Azabağaoğlu (ground-anomaly track); each change names its actual owner.
