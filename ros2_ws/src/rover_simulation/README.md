# rover_simulation

Current core simulation plan includes seeded inert-target worlds and a hardware-independent synthetic ground-detector adapter publishing the contract 1.2 reading/status topics from `ground_detector_link`. Ground truth remains test-only; production anomaly nodes cannot read it. Exact physical response remains TBD until hardware characterization.

Gazebo Fortress worlds, plugins and bridges for the canonical rover.

Status: skeleton. Implement only against the canonical Interface v1 and Architecture Freeze v0.1. Environment-specific adapters may differ; public topic/frame/Gateway semantics may not. Unknown hardware parameters remain TBD.

Each selected physical component requires a geometry reference plus behavior plugin/adapter/fault model. Fidelity states follow `DIGITAL_TWIN_FIDELITY_PLAN.md`; CAD appearance alone is not accepted simulation behavior. The generic tracked sandbox (Fortress `TrackedVehicle`/`TrackController`) is explicitly non-canonical for fabrication.
