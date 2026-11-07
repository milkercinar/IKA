# Digital Twin Scope

Current L1/L2 scope includes a generic `ground_detector_link` and synthetic normalized readings for software integration. It does not claim real detector physics, sensitivity, depth, soil response or EMI behavior. The exact device/head/mount and correlated model enter only after accepted BOM/CAD/bench evidence.

The one canonical Gazebo Fortress rover is currently an explicitly generic L1 simulation-only integration model because no accepted complete BOM/CAD exists. A partial tracked physical platform is `reported_present_unverified`. Its logical interfaces include tracked-base behavior, one generic simulated 4D/3D LiDAR, IMU, GNSS, wheel/track odometry, one front RGB camera and a repeatable obstacle/navigation world. These simulated devices are not physical inventory. A future revision may become BOM/CAD-matched only after Oğuzhan updates hardware state and reviewed mechanical CAD exists.

Priority is interface/mission validation followed by evidence-based physical correlation, not unsupported claims of perfect physics. Physical parameters remain labeled TBD until selected/measured. A generic simulation-only tracked sandbox precedes accepted hardware selection but is not the canonical mechanical twin. Personal rover forks are not authoritative. TURAN's removable front-module scenarios are future product simulation targets after interface/ADR gates; current synthetic ground-detector fixture is not a physical module model. [TURAN validation matrix](../11_testing/TURAN_PRODUCT_VALIDATION.md).

Acceptance and package ownership are defined in [GAZEBO_ROVER_SPEC.md](GAZEBO_ROVER_SPEC.md); fidelity and CAD/BOM traceability are defined in [DIGITAL_TWIN_FIDELITY_PLAN.md](DIGITAL_TWIN_FIDELITY_PLAN.md).
