# Roadmap

## Core Sequence

1. Freeze contracts/dev environment (v0.1 complete as design).
2. Define mission/system requirements and compare exact hardware candidates.
3. Accept BOM H3; hand exact datasheet/CAD/constraints package to Ahmet.
4. In parallel: Ahmet's team develops canonical CAD/fabrication; Rover Core develops sim-only sandbox then imports reviewed CAD and component behavior.
5. Fake Rover + Ground Station mission/telemetry implementation.
6. CAD-matched Fortress rover with LiDAR, IMU, GNSS, odometry and front RGB camera behavior.
7. Local EKF + 2D SLAM Toolbox map + Nav2 single-target mission and manual/safety command chain.
8. Detection/segmentation and stable ROS output.
9. Electrical-owner-approved power/safety, selected Jetson/vehicle adapters and controlled physical integration.
10. As-built correlation, repeated end-to-end scenario and measured field results.
11. Optional RGB–LiDAR colored point cloud only after core acceptance.

Integrate every 1–2 weeks using target selection -> navigate -> map -> observe -> report.

## Parallel Hardware / Mechanical / Simulation Gates

| Gate | Required output | Owner/status |
| --- | --- | --- |
| H0 requirements | Mission, terrain, payload, runtime, dimensions, budget/term constraints | Oğuzhan coordinates; numeric targets TBD |
| H1-H2 candidates/review | Exact model evidence and cross-discipline assessment | Rover Core + Mechanical + AI/GCS; electrical review TBD |
| H3 BOM freeze | Accepted manufacturer/part-number revision | Project decision |
| H4 CAD handoff | Datasheets/CAD/keep-outs delivered to Ahmet | Oğuzhan -> Ahmet |
| M1 canonical CAD | Native CAD, STEP/drawings, mass/mount evidence | Ahmet lead; Sümeyye/team |
| DT1 digital twin | Xacro/URDF, collision/inertia and plugins/adapters | Oğuzhan/Rover Core |
| P1 fabrication | Manufactured assembly and as-built deviations | Ahmet/team; electrical owner for power safety |
| DT2 correlation | Sim-vs-measured experiments and updated model | Shared integration |

Calendar dates remain TBD until the school interim/final deadlines are recorded; AI must not invent them.

## Contingency

If procurement/sponsorship blocks the physical rover, deliver the same mission on the canonical simulation with documented limitations. Do not fork the contract.

## Future

Drone Dock and autonomous drone are later-period vision. Beach cleaner, robot arm and mine detector are not on the current roadmap.
