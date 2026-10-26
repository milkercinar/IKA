# ai/ — AI/Perception Product Area

Shared, reviewed AI/Perception artifacts that are not ROS packages. ROS nodes live in `ros2_ws/src/rover_perception`; task records live in `workspaces/ai_perception/`.

| Path | Content |
| --- | --- |
| `datasets/<version>/` | Versioned dataset definitions per [DATASET_STANDARD.md](../docs/06_ai_perception/DATASET_STANDARD.md): README, `metadata/`, `splits/`, build config. |
| `datasets/tools/` | Dataset build and validation scripts. |
| `eval/` | Reusable model evaluation scripts and pinned experiment env lock files. |
| `train/` | Training/fine-tune scripts (training packages stay out of the team image). |
| `experiments/EXP_AI_###/` | Experiment records per [TEST_AND_EXPERIMENT_STANDARD.md](../docs/11_testing/TEST_AND_EXPERIMENT_STANDARD.md): README with setup/procedure/results plus small metric files; weights and raw outputs stay outside Git. |

Large data (images, annotated JSON, weights) never goes into Git. It lives under `${IKA_DATA_ROOT:-~/ika_data}` on each machine; the shared team storage location is TBD.

Owners: Mustafa İlker Çınar (visual track) and Baran Azabağaoğlu (ground-anomaly track); each change names its actual owner.
