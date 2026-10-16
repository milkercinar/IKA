# Roadmap

## Core Sequence

1. Freeze contracts/dev environment (v0.1 complete as design).
2. Build one explicitly generic simulation-only rover with canonical clock/TF/sensor/Gateway contracts.
3. Fake Rover + Ground Station mission/telemetry implementation.
4. Simulation-only local EKF + 2D SLAM Toolbox + Nav2 mission and command-safety chain.
5. Detection/segmentation from public/synthetic/Gazebo/replay data and stable ROS output.
6. Simulation fault/performance experiments and end-to-end hazardous-area scenario.
7. Future gate, only when Oğuzhan activates it: define hardware requirements/candidates and accept exact BOM H3.
8. Hand exact datasheet/CAD/constraints package to Ahmet; develop canonical fabrication CAD and BOM/CAD-matched twin.
9. Electrical-owner-approved power/safety, received Jetson/vehicle adapters and controlled physical integration.
10. As-built correlation, repeated end-to-end scenario and measured field results.
11. Optional RGB–LiDAR colored point cloud only after core acceptance.

Integrate every 1–2 weeks using target selection -> navigate -> map -> observe -> report.

## Parallel Hardware / Mechanical / Simulation Gates

All H0–DT2/P1 rows below are future gates. They are not active/completed hardware work and do not indicate that any part is selected, ordered or present.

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

Calendar dates remain TBD until the school interim/final deadlines are recorded; AI must not invent them.

## Contingency

If procurement/sponsorship blocks the physical rover, deliver the same mission on the canonical simulation with documented limitations. Do not fork the contract.

## Future

Drone Dock and autonomous drone are later-period vision. Beach cleaner, robot arm and mine detector are not on the current roadmap.
