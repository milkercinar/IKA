# Physical Platform Integration Architecture

Status: Canonical requirements and handoff architecture. Exact models, ratings, dimensions and pinouts remain evidence-gated.

Current truth source: [CURRENT_HARDWARE_STATE.md](CURRENT_HARDWARE_STATE.md). This document contains no calendar; dates/deadlines are managed outside the repository.

2026-11-04 ürün yönü: [TURAN sabit platform + çıkarılabilir ön modül](../00_overview/TURAN_PRODUCT_ARCHITECTURE.md), [Airy 96/UM982/RGB aday yerleşimi](TURAN_SENSOR_AND_GNSS_DESIGN.md) ve [modül standardı](../09_modules/module_standard.md) bu genel fiziksel gereksinimlerin üzerine tasarım girdisidir. Ön dedektör mount'u artık ilk çıkarılabilir zemin araştırma modülünün parçası olarak hedeflenir; modülün enerji/veri/kilit arayüzü Nisa/Ahmet/Oğuzhan ortak kabulüne tabidir. Mevcut sim dedektörü fiziksel modülün kanıtı değildir.

## 1. System Intent

The physical tracked rover must be operable and serviceable without routinely opening or disassembling the hull. Its external interfaces, power switching, sensor structures and internal packaging are designed as one system:

```text
Battery/BMS/service disconnect
        -> main fuse
        -> main contactor -> traction branch -> motor drivers -> motors
                         -> compute branch -> Jetson / MCU
                         -> sensor branch  -> LiDAR / cameras / GNSS / detector

External key switch -> contactor control chain
Physical E-stop ----> independent traction-safe-state chain
External charge port -> charge protection/interlock -> battery/BMS

Rigid LiDAR-camera mast -> calibrated 3D/color perception
Two GNSS antenna masts -> measured onboard baseline / receiver-defined solution
Separate comms mast/feed-through -> private field link
Front detector mount -> repeatable height/swath relative to base_link
```

This is a functional architecture, not a wiring diagram. Nisa freezes electrical values and schematics; Ahmet owns mechanical CAD/as-built; Oğuzhan owns software interfaces, adapters, calibration integration and digital-twin correlation.

## 2. External Operator and Service Interfaces

The externally accessible panel or protected interface zone shall provide:

- Metal/keyed operator master switch controlling the contactor control circuit.
- Physical E-stop accessible without opening the rover.
- Protected external charge port.
- Clear labels for OFF/ON, E-stop, charging and service state.
- Optional state indicators only after their electrical meaning is frozen.
- Weather/dust protection target, connector cap/retention, strain relief and accidental-actuation protection; exact IP target TBD.

The key switch is not automatically a service disconnect or E-stop. The contactor does not replace branch protection. A software stop does not replace any physical isolation function.

## 3. Power Switching and Protection

Required functional chain:

1. Battery and BMS identity/limits recorded.
2. Service isolation method defined for maintenance.
3. Main fuse positioned electrically close to the battery positive source as the accepted layout permits.
4. Appropriately rated contactor switches the intended main/traction path; the key switch handles only the reviewed control circuit unless its datasheet explicitly proves otherwise.
5. Traction, compute and sensor/radio branches have coordinated protection and documented return/ground strategy.
6. Physical E-stop drives the defined safe state without depending on ROS, Jetson, MQTT or network health.
7. Contactor coil suppression, auxiliary-state feedback and precharge/anti-spark need are evaluated from the selected components; none is assumed complete.

Exact fuse ratings, wire gauges, contactor voltage/current/break rating, DC-DC rails and timeouts remain TBD until datasheet plus measurement review.

## 4. External Charging

The tank must be chargeable without removing body panels. The charge interface shall be mechanically protected, keyed/polarized and inaccessible to accidental shorting. Acceptance requires:

- Charger compatible with recorded battery chemistry, series count, BMS and allowed charge current.
- Port and wiring rated for the actual charge path.
- Charge/drive interlock: propulsion is electrically and logically disabled while charging.
- Contactor and BMS behavior during charging documented; no assumed topology.
- Cover/seal, mounting, bend radius, strain relief and clear labeling.
- Polarity, insulation, continuity, temperature and interlock bench tests before routine use.

The port is not used until the exact charger/battery/BMS chain and Nisa's schematic/acceptance record are complete.

## 5. LiDAR–Camera Calibration Mast

LiDAR and the camera system share a rigid mast assembly with stable, measurable datums. Requirements:

- LiDAR field of view is not occluded by camera brackets, GNSS masts, communication antennas or cables.
- The minimum core camera is the front RGB camera. Mount provision may support additional RGB cameras, but their number, frames and ROS topics remain TBD/ADR-gated.
- Camera optical axes, LiDAR origin and mounting surfaces have accessible measurement references.
- Removal/reinstallation is keyed or dowelled where practical so extrinsics are repeatable; recalibration remains mandatory when acceptance thresholds are exceeded.
- Vibration, torsion, wind loading, cable pull and thermal movement are considered.
- Camera intrinsic calibration, LiDAR-camera extrinsics and timestamp synchronization are separate deliverables; CAD dimensions alone are not calibration.
- Raw camera and LiDAR timestamps are preserved. Hardware sync versus ApproximateTime is selected only after device evidence.

Minimum software success is a front-camera colorized point cloud. Multi-camera wide/360 panorama artık ürün hedefidir; mast provision'ı kendi başına kapsama kanıtı değildir ve yeni ROS frame/topic için accepted ADR gerekir.

## 6. Dual GNSS/RTK Antenna Mounting

Two onboard GNSS antenna mast positions are required. Mechanical work records the surveyed antenna reference points and baseline relative to `base_link`. The design provides:

- Open-sky visibility and minimal self-shadowing.
- Rigid, repeatable antenna positions.
- Separation from communication transmit antennas, high-current cabling, DC-DC converters and motor wiring subject to receiver/vendor guidance.
- Protected coax routing, bend radius, strain relief and service access.
- A measured as-built baseline and orientation.

Two physical mounts do not prove dual-antenna heading support. Receiver count, antenna compatibility, correction link, moving-baseline/heading capability and ROS driver behavior are TBD. The canonical `gnss_link` remains the solution reference until exact hardware justifies additional frames by ADR.

## 7. Communication Interface

Field communication hardware is not selected. Mechanical/electrical design reserves a separate antenna mast or external feed-through and internal modem/radio envelope. It shall:

- Avoid blocking LiDAR/camera/GNSS fields of view.
- Respect RF separation and grounding requirements determined from the selected equipment.
- Keep RF/coax/data routes separate from noisy traction cabling where evidence requires.
- Provide weatherproofing, strain relief, service replacement and labelled internal termination.

Mesh is a candidate class, not a frozen technology. Remote system boundary remains Gateway/API/MQTT; raw DDS over the public internet is prohibited.

## 8. Ground Detector Integration

The detector uses the existing `ground_detector_link` logical frame and stable normalized ROS contract. Mechanical design owns height, front/diagonal swept footprint, impact protection, cable protection and service/breakaway behavior. Electrical owns power, isolation, shielding, grounding and motor/radio/DC-DC interference testing. AI owns evidence filtering/clustering; Oğuzhan owns localization/TF, adapter, keep-out and replanning.

No-signal or rover traversal is never safe/cleared evidence. Real hazardous testing is outside independent student operation.

## 9. Internal Packaging

Internal layout must separate or control interactions among:

- Battery/main protection/contactor and traction wiring.
- Motor drivers and noisy power electronics.
- Jetson, carrier, storage and cooling airflow.
- Sensor power/data distribution.
- GNSS and communication RF/coax.
- Detector electronics and sensitive signal routes.
- ESP32/MCU boards and service/programming access.

Ahmet owns envelope, mounting, ventilation and service access; Nisa owns electrical clearances, harness, grounding and protection; Oğuzhan owns connector/interface requirements and device bring-up. Every installed item receives an ID, connector label and as-built location.

## 10. Handoff and Acceptance Loop

```text
Oğuzhan mission/software/interface requirements
 + AI camera/FOV/inference requirements
 + Nisa electrical/protection/EMI requirements
        -> Ahmet/Sümeyye Sultan Çetinkaya parametric layout and CAD
        -> cross-discipline review
        -> fabrication/assembly revision
        -> Nisa continuity/insulation/power/interlock acceptance
        -> Oğuzhan driver/TF/timestamp/calibration bring-up
        -> AI/Ground consumer integration
        -> as-built measurements update BOM/CAD/URDF/Gazebo
```

No discipline silently changes another discipline's interface. Component substitutions create a revision and impact review. A visually correct CAD model does not prove electrical, RF, sensing or software behavior.

## 11. Evidence Required Before Physical Autonomous Motion

- Exact battery, driver, motor, contactor, fuse, E-stop, wiring and charge-path identity.
- Signed/reviewed electrical schematic and power budget.
- Key-off, E-stop and charge-interlock behavior verified without ROS dependency.
- Manual low-speed control and physical observer procedure.
- Power-on procedure keeps the rover still for the first 3 s (GLIM `NAIVE` gravity/heading initialisation; ADR 2026-11-24 "R6/R12 GLIM Açılışı `NAIVE`", approved by Oğuzhan 2026-11-25). The map heading is the start heading, not geographic north.
- Motor-driver private adapter, velocity limits and watchdog verified.
- `rover_vehicle` command/LiDAR freshness interlocks verified.
- Sensor mount/as-built coordinates and cable retention verified.
- No loose/open conductors; covers and mechanical retention installed.
- Test ID, Git commit, BOM revision, CAD/as-built revision and responsible reviewers recorded.

Until these gates pass, physical work is bench/manual pre-integration and must not be described as autonomous-field-ready.
