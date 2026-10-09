# rover_simulation

Gazebo Fortress worlds, plugins and bridges for the canonical rover.

Status: skeleton. Implement only against the canonical Interface v1 and Architecture Freeze v0.1. Environment-specific adapters may differ; public topic/frame/Gateway semantics may not. Unknown hardware parameters remain TBD.

Each selected physical component requires a geometry reference plus behavior plugin/adapter/fault model. Fidelity states follow `DIGITAL_TWIN_FIDELITY_PLAN.md`; CAD appearance alone is not accepted simulation behavior. The generic tracked sandbox (Fortress `TrackedVehicle`/`TrackController`) is explicitly non-canonical for fabrication.
