# Digital Twin Fidelity Plan

Status: Canonical process. Current level is L1 simulation-only; no physical hardware or accepted exact BOM exists.

The project goal is to make every selected rover component represented in simulation with the same logical interfaces and a justified behavior model. CAD geometry alone does not simulate a sensor, motor, encoder, battery or network. Each component therefore needs both a **geometry representation** and a **behavior adapter/model**.

## Fidelity Levels

| Level | Meaning | Evidence |
| --- | --- | --- |
| L0 Contract | Fake data exercises canonical schemas/topics | Contract tests and fixtures |
| L1 Generic tracked sandbox | Generic tracked base (Fortress TrackedVehicle/TrackController) and placeholder sensors prove launch/TF/control flow | Clearly labeled simulation-only parameters |
| L2 CAD matched | Selected BOM and Ahmet's approved CAD revision define geometry, mounts, mass source and collision assets | BOM + CAD handoff revisions |
| L3 Datasheet behavior | Gazebo plugins/adapters use selected device FOV/range/rate/noise/latency/protocol capabilities where support exists | Datasheet-to-parameter trace |
| L4 Correlated twin | Received/assembled hardware measurements tune model and quantify error | Bench/field experiments and as-built revision |

L1 is the active development baseline until Oğuzhan explicitly records hardware arrival. It is canonical for shared software integration and contract testing, but it is not a mechanical/fabrication twin and must not drive fabrication. The twin reaches L2 only after a future exact BOM selection and mechanical handoff.

The single L1 envelope registry is `config/simulation/sandbox_dimensions.yaml`. Values copied into Nav2/Xacro/plugin syntax remain derived consumers and must be validated against that file. When the accepted BOM/CAD revision arrives, the team replaces the sandbox revision through an explicit impact review; it does not silently relabel generic dimensions as CAD or measured data.

## Component Representation

| Physical component | Geometry/CAD responsibility | Simulation behavior responsibility |
| --- | --- | --- |
| Chassis/tracks/suspension | Mechanical assembly, collision envelopes, mass/CoG | Rigid track links driven by Fortress TrackedVehicle/TrackController surface velocity; friction/slip tuned later against measurements |
| Motors/gearboxes/drivers | Mount, envelope, mass, cooling, transmission | Command limits, acceleration, saturation, delay, watchdog and odometry adapter; actual values TBD until selected/measured |
| Encoders | Mount/interface note | Odometry rate/resolution/noise/dropout model |
| LiDAR | Exact body/mount/FOV keep-out | PointCloud2 rate, FOV, range/noise/dropout and timestamp behavior |
| IMU | Rigid mount/alignment/isolation | Imu axes, rate, bias/noise and covariance policy |
| GNSS/RTK | Antenna/receiver placement | NavSatFix quality/dropout/noise; correction service behavior where practical |
| Front RGB camera | Body/lens mount/FOV | Image/CameraInfo resolution, rate, FOV, latency/noise and calibration files |
| Compute/network/storage | Envelope, mass, cooling, connector/service access | Health, load/latency/network fault injection; not transistor-level emulation |
| Battery/BMS/power | Enclosure, mass, cooling and safe access | Battery/health state and fault scenarios; electrical safety is never certified by simulation |

## Parallel Work After Hardware Freeze

```text
Accepted BOM H3
      |
      +-> Ahmet/Sümeyye: CAD -> drawings -> fabrication -> as-built measurements
      |
      +-> Oğuzhan: CAD import -> Xacro/URDF -> collision/inertia -> plugins/bridges
      |
      +-> AI/GCS: selected camera/compute/network constraints -> adapters and tests
      |
      +-> Nisa Koyak: power/safety and electrical-interface design review
```

The streams reunite at revisioned reviews. A BOM change invalidates affected CAD, Xacro, simulation parameters and tests until impact is resolved.

## Acceptance

- Same canonical ROS topic/type/frame/QoS between Gazebo and physical adapters.
- Same Gateway MQTT schemas for Fake/Gazebo/Physical.
- CAD/BOM/Xacro/simulation revisions recorded together.
- Visual and simplified collision meshes are distinguished.
- Mass/inertia and sensor parameters identify their evidence source.
- Deviations from real hardware are recorded, not hidden.
- After hardware exists, `EXP_*` results compare simulated and measured behavior; unmeasured fidelity remains an assumption.

Simulation supports engineering and integration but does not certify E-stop, power safety, structural strength, environmental protection or real-world stopping distance.
