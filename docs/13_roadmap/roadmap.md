# Roadmap

2026-11-04 TURAN modüler ürün yönü için [ürün mimarisi](../00_overview/TURAN_PRODUCT_ARCHITECTURE.md), [modül standardı](../09_modules/module_standard.md) ve [doğrulama matrisi](../11_testing/TURAN_PRODUCT_VALIDATION.md) geçerlidir. Aşağıdaki R-MVP sırası mevcut simülasyon teslim planıdır; yeni kamera/modül/GNSS hedefleri tamamlanmış veya frozen interface değildir. Kod görevleri ayrı ADR ve kabul kanıtıyla açılır.

## Core Sequence

1. Freeze contracts/dev environment (v0.1 complete as design).
2. First bring up one explicitly generic simulation-only rover in Fortress: R2 world/spawn/single advancing `/clock`/TF smoke, then R3 canonical sensors/bridge and R4 tracked drive/odometry.
3. Fake Rover + Ground Station mission/telemetry implementation.
4. R5 local EKF, then R6 evidence-backed 3D mapper/2D SLAM/2.5D traversability choice and map products; preserve one TF publisher per edge.
5. R7 vehicle command/LiDAR freshness interlock, then R8 Nav2/teleop/Collision Monitor acceptance before autonomous survey motion.
6. R13 bounded coverage/`SurveyArea`, then R14 synthetic anomaly -> uncertainty keep-out -> autonomous replan, including partial/unreachable outcomes.
7. R9 ROS Gateway survey/telemetry parity; R15 minimum front RGB-LiDAR colorized 3D cloud with AI handoff; R10/R11 Ground/AI end-to-end integration.
8. R12 simulation fault/performance experiments, repeatable end-to-end mine-aware survey demo and software acceptance candidate.
9. Paralel fiziksel ürün kapısı: mevcut kısmi şasinin as-is kanıtı, Airy 96/UM982 dahil aday karşılaştırması, çoklu kamera ve modül arayüzü; exact BOM ancak kabul kararından sonra H3.
10. Hand exact datasheet/CAD/constraints package to Ahmet; develop canonical fabrication CAD and BOM/CAD-matched twin.
11. Nisa-approved power/EMI/safety, received compute/vehicle/detector adapters and controlled inert-target integration.
12. As-built correlation, repeated end-to-end scenario and measured controlled-field results.
13. Çoklu RGB/panorama, çıkarılabilir zemin araştırma modülü ve modül-aware navigasyon yeni ürün hedefidir; bugünkü tek ön kamera/tek mantıksal dedektör contract'ının üstüne ADR, interface ve sim kabulüyle eklenir. Semantic enrichment sonraki aşamadır.

Integrate every 1–2 weeks using target selection -> navigate -> map -> observe -> report. The target weeks and shared G01-G12 gates are in root `deadlines.pdf`; Oğuzhan's testable MVP order and weekly crosswalk are in `people/oguzhan_elmas/MVP_PLAN.md`. The target is software/simulation acceptance by 31 December 2026, conditional physical delivery by 31 January 2027. Dates do not substitute for tests or hardware receipt.

## Parallel Hardware / Mechanical / Simulation Gates

The partial tracked platform is `reported_present_unverified` under `CURRENT_HARDWARE_STATE.md`; as-is inventory/pre-integration may proceed in parallel. H0-H4 below are evidence gates, not claims that missing sensors are selected, ordered or present. Physical motion remains blocked until Nisa's electrical acceptance and Rover Core vehicle interlocks pass.

| Gate | Required output | Owner/status |
| --- | --- | --- |
| H0 requirements | Mission, terrain, payload, runtime, dimensions, budget/term constraints | Future: Oğuzhan activates/coordinates; numeric targets TBD |
| H1-H2 candidates/review | Exact model evidence and cross-discipline assessment | Rover Core + Mechanical + AI/GCS + Nisa electrical review |
| H3 BOM freeze | Accepted manufacturer/part-number revision | Project decision |
| H4 CAD handoff | Datasheets/CAD/keep-outs delivered to Ahmet | Oğuzhan -> Ahmet |
| M1 canonical CAD | Native CAD, STEP/drawings, mass/mount evidence | Ahmet lead; Sümeyye/team |
| DT1 digital twin | Xacro/URDF, collision/inertia and plugins/adapters | Oğuzhan/Rover Core |
| P1 fabrication | Manufactured assembly and as-built deviations | Ahmet/team; Nisa for power/electrical safety |
| DT2 correlation | Sim-vs-measured experiments and updated model | Shared integration |

The coordination target dates are recorded in `deadlines.pdf` (W01-W14). School-administrative dates not verified there remain TBD. AI must distinguish planned dates from accepted hardware/test evidence.

## Contingency

If procurement/sponsorship blocks the physical rover, deliver the same mission on the canonical simulation with documented limitations. Do not fork the contract.

## Future

Drone Dock/autonomous drone ve robot kol ileriki ürün/modül fikirleridir, mevcut SDP yol haritasında uygulanacak iş değildir. Mine-aware bounded-area survey ve core 3D mapping güncel yol haritasındadır; operational clearance claim kurulmaz.
