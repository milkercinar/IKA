# Ground Detector Requirements — Hardware TBD

Status: current core logical requirement; **no physical detector selected, ordered, received or verified**. The 2026-11-04 TURAN product target packages the future physical detector as the first removable front ground-survey module; today's single logical `ground_detector_link`, synthetic fixture and `SurveyArea` remain the active software contract. Module lock/identity/CAN is not implemented; see [module standard](../09_modules/module_standard.md).

## Procurement Inputs

Exact ürün karşılaştırmasında en az şu kanıtlar istenir:

- Algılama prensibi ve intended use; üretici performans/test dokümanı.
- Tek başlıkla etkili tarama genişliği, hız/yükseklik toleransı ve zemin etkisi.
- Raw/processed output erişimi, örnekleme/timestamp yeteneği ve CAN/UART/Ethernet/analog/digital interface.
- Health/self-test/fault output; kalibrasyon ve warm-up ihtiyacı.
- Supply voltage/current/power, ingress/environment rating, operating temperature.
- Head/controller mass/envelope, mounting/keep-out, minimum ground clearance and cable bend constraints.
- EMI/grounding/shielding guidance and interaction with motors, DC-DC, compute and radios.
- ARM64/Linux/ROS integration feasibility, SDK/license and logging/replay access.
- Test targets, soil dependence, false positive/negative evidence and maintainability.

Priority is one accessible head if it can cover the required rover swept path under validated conditions. Detector count is not frozen before evidence. If one head cannot cover the rover footprint plus localization/overlap margin, the team either constrains maneuver geometry or evaluates additional heads through an ADR; silent geometry expansion is forbidden.

## Additional System Needs

The detector alone is insufficient. The system also needs:

- stable 3D localization and time synchronization;
- measured detector-to-`base_link` transform and position uncertainty;
- terrain/height tracking and a valid-scan quality model;
- coverage and swept-path planning;
- anomaly clustering and evidence logging;
- traversability and dynamic keep-out integration;
- electrical isolation/EMI control;
- adjustable/protected mount and cable routing;
- inert-target calibration/test fixtures and repeatable soil/test records.

## Interface Boundary

Vendor-specific raw protocol remains inside the device adapter. The canonical public output is `/sensors/ground_detector/reading` using `rover_interfaces/msg/GroundDetectorReading`; diagnostics use `/sensors/ground_detector/status`. Fake, Gazebo and future physical adapters publish the same normalized semantics. Normalization parameters are versioned and measured; they are never guessed from an undocumented signal.

## Acceptance Gates

1. Requirement-only (today).
2. Candidate evidence and cross-team review.
3. Accepted exact BOM/model and interface evidence.
4. Nisa electrical/EMI bench approval; Ahmet mount/CAD approval.
5. Oğuzhan driver/TF/timestamp/health integration.
6. Inert-target controlled characterization.
7. Only with competent authority and separate approval: any external real-field evaluation.

References: [IMAS 03.40](https://www.mineactionstandards.org/standards/03-40/) and the IMAS Test & Evaluation Protocol listing for metal detectors. Referencing these does not mean this student project is accredited or operationally cleared.
