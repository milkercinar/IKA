# rover_simulation

Current core simulation plan includes seeded inert-target worlds and a hardware-independent synthetic ground-detector adapter publishing the contract 1.2 reading/status topics from `ground_detector_link`. Ground truth remains test-only; production anomaly nodes cannot read it. Exact physical response remains TBD until hardware characterization.

Gazebo Fortress worlds, plugins and bridges for the canonical rover.

Status: **R2 world + clock bridge implemented** (sensors R3, tracked drive R4 pending). Implement only against the canonical Interface v1 and Architecture Freeze v0.1.

## Contents (R2)

| Path | Purpose |
| --- | --- |
| `worlds/ika_survey_field.sdf` | Canonical world: flat ground, visual 30 m × 30 m survey-field outline, static obstacles (two boxes, wall, pillar) and an ~8° ramp for later 3D/2.5D tests. Simulation-only; not a real site. |
| `launch/world.launch.py` | Starts Fortress (`headless:=true` for server only) and `ros_gz_bridge` from `config/gz_bridge.yaml`. Maps the project `GZ_PARTITION` to Fortress's `IGN_PARTITION`; fails if `GZ_PARTITION` is missing. |
| `config/gz_bridge.yaml` | Bridge mappings; R2 bridges `/clock` only. Later MVPs append sensor/drive topics with exact contract names. |

Physics step is 4 ms (as in the upstream Fortress tracked-vehicle example). Sensor links are merged into `base_link` by SDF conversion; only the track links stay separate (`preserveFixedJoint`). R3 sensor plugins must therefore set their ROS `frame_id` explicitly.
 Environment-specific adapters may differ; public topic/frame/Gateway semantics may not. Unknown hardware parameters remain TBD.

Each selected physical component requires a geometry reference plus behavior plugin/adapter/fault model. Fidelity states follow `DIGITAL_TWIN_FIDELITY_PLAN.md`; CAD appearance alone is not accepted simulation behavior. The generic tracked sandbox (Fortress `TrackedVehicle`/`TrackController`) is explicitly non-canonical for fabrication.
