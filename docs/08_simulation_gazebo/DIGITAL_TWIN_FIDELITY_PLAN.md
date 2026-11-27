# Digital Twin Fidelity Plan

Status: Canonical process. Software baseline is L1; a partial physical platform is reported present but remains unverified and not yet correlated.

TURAN yeni ürün hedefinde sim LiDAR 2026-11-04'ten beri Airy 96 **aday datasheet** profilidir (96 kanal, öne yatay; kalibre/seçilmiş değil) ve gövde zarfı Oğuzhan'ın bildirdiği as-is ölçülerdir; bu L2/L3'ün tamamı değildir; tek ön kamera panorama değildir; sentetik dedektör çıkarılabilir fiziksel modül değildir. [Airy/UM982/RGB tasarımı](../03_hardware/TURAN_SENSOR_AND_GNSS_DESIGN.md), [modül standardı](../09_modules/module_standard.md) ve [sim kabul matrisi](../11_testing/TURAN_PRODUCT_VALIDATION.md) L2/L3'e geçiş için gereksinimlerdir. Modül tak/çıkar, kilit/health/kalibrasyon, modül kaynaklı FoV kör alanı, değişen footprint ve çift-antenden heading modelleri ancak revizyonlu BOM/CAD/ADR ve deneyle eklenir.

The project goal is to make every selected rover component represented in simulation with the same logical interfaces and a justified behavior model. CAD geometry alone does not simulate a sensor, motor, encoder, battery or network. Each component therefore needs both a **geometry representation** and a **behavior adapter/model**.

## Fidelity Levels

| Level | Meaning | Evidence |
| --- | --- | --- |
| L0 Contract | Fake data exercises canonical schemas/topics | Contract tests and fixtures |
| L1 Generic tracked sandbox | Generic tracked base (Fortress TrackedVehicle/TrackController) and placeholder sensors prove launch/TF/control flow | Clearly labeled simulation-only parameters |
| L2 CAD matched | Selected BOM and Ahmet's approved CAD revision define geometry, mounts, mass source and collision assets | BOM + CAD handoff revisions |
| L3 Datasheet behavior | Gazebo plugins/adapters use selected device FOV/range/rate/noise/latency/protocol capabilities where support exists | Datasheet-to-parameter trace |
| L4 Correlated twin | Received/assembled hardware measurements tune model and quantify error | Bench/field experiments and as-built revision |

L1 remains the active software baseline. It is canonical for shared integration and contract testing, but not a fabrication twin. As-is measurements of the reported-present chassis may begin L2 preparation; absent sensors/power parts remain parametric. L2 requires revisioned BOM evidence and mechanical handoff, not physical presence alone.

The single L1 envelope registry is `config/simulation/sandbox_dimensions.yaml`. Values copied into Nav2/Xacro/plugin syntax remain derived consumers and must be validated against that file. When the accepted BOM/CAD revision arrives, the team replaces the sandbox revision through an explicit impact review; it does not silently relabel generic dimensions as CAD or measured data.

## Terrain Fidelity (R16)

Until 2026-11-24 the L1 ground was physically flat (`terrain_v0.2` relief visual only). The rough-terrain world ([ROUGH_TERRAIN_TEST_WORLD.md](ROUGH_TERRAIN_TEST_WORLD.md)) makes collision geometry equal to the visual relief: slopes, cross-slopes, heightmap/mesh mountains, pits, cliff edges, stairs and steps. Whether DART + Fortress TrackedVehicle behave plausibly there (climb, slip, step, stairs) is measured first (EXP_TERRAIN_001). Track-soil interaction, loose gravel/soil, rock motion and real stopping distance stay unmodelled; terrain results are simulation evidence, not physical capability.

## Component Representation

| Physical component | Geometry/CAD responsibility | Simulation behavior responsibility |
| --- | --- | --- |
| Chassis/tracks/suspension | Mechanical assembly, collision envelopes, mass/CoG | Rigid track links driven by Fortress TrackedVehicle/TrackController surface velocity; friction/slip tuned later against measurements |
| Motors/gearboxes/drivers | Mount, envelope, mass, cooling, transmission | Command limits, acceleration, saturation, delay, watchdog and odometry adapter; actual values TBD until selected/measured |
| Encoders | Mount/interface note | Odometry rate/resolution/noise/dropout model |
| LiDAR | Exact body/mount/FOV keep-out | PointCloud2 rate, FOV, range/noise/dropout and timestamp behavior |
| IMU | Rigid mount/alignment/isolation | Imu axes, rate, bias/noise and covariance policy |
| GNSS/RTK | Two onboard antenna mast positions, measured baseline, receiver envelope TBD | NavSatFix quality/dropout/noise; dual-heading only if selected hardware supports it |
| Front RGB camera | Rigid common LiDAR-camera mast, datum, body/lens mount/FOV | Image/CameraInfo plus core visible-point colorization; extra cameras ADR-gated |
| Compute/network/storage | Envelope, mass, cooling, connector/service access | Health, load/latency/network fault injection; not transistor-level emulation |
| Battery/BMS/power | Enclosure, external keyed control, contactor/fuses/E-stop, charge port and safe service access | Battery/health/charge-interlock fault states; electrical safety is never certified by simulation |
| Field communication | Separate mast/feed-through and protected RF routing | Link latency/loss/disconnect models behind Gateway; raw DDS is not the remote boundary |

## Parallel Work After Hardware Freeze

```text
Accepted BOM H3
      |
      +-> Ahmet/Sümeyye Sultan Çetinkaya: CAD -> drawings -> fabrication -> as-built measurements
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
