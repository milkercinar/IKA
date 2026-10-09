# Digital Twin Scope

The one canonical Gazebo Fortress rover currently begins as an explicitly generic L1 simulation-only integration model because no hardware/BOM/CAD exists. Its logical interfaces include tracked-base behavior, one simulated 4D/3D LiDAR, IMU, GNSS, wheel/track odometry, one front RGB camera and a repeatable obstacle/navigation world. These simulated devices are not physical inventory. A future revision may become BOM/CAD-matched only after Oğuzhan updates hardware state and reviewed mechanical CAD exists.

Priority is interface/mission validation followed by evidence-based physical correlation, not unsupported claims of perfect physics. Physical parameters remain labeled TBD until selected/measured. A generic simulation-only tracked sandbox precedes hardware selection but is not the canonical mechanical twin. Personal rover forks and current-scope module simulations are not allowed.

Acceptance and package ownership are defined in [GAZEBO_ROVER_SPEC.md](GAZEBO_ROVER_SPEC.md); fidelity and CAD/BOM traceability are defined in [DIGITAL_TWIN_FIDELITY_PLAN.md](DIGITAL_TWIN_FIDELITY_PLAN.md).
