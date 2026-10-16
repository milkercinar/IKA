# Ahmet Bağcı Mechanical Team — Onboarding

Lead: Ahmet Bağcı. Team member: Sümeyye. Future members are added by the project team and named in each task.

## Mandatory Read Order

Read `AI_CONTEXT.md`, `AGENTS.md`, `PROJECT_STATUS.md`, `docs/03_hardware/CURRENT_HARDWARE_STATE.md`, System Architecture, `HARDWARE_SELECTION_AND_BOM.md`, `GROUND_DETECTOR_REQUIREMENTS.md`, `HARDWARE_TO_CAD_HANDOFF.md`, Gazebo Rover Spec, Digital Twin Fidelity Plan, survey role/safety docs, `compatibility/frames.yaml`, `config/hardware/bom.yaml`, `config/mechanical/cad_handoff.yaml`, then `workspaces/mechanical/` records. Resolve the actual owner in `people/registry.yaml`: Ahmet reads `people/ahmet_bagci/PROFILE.md` + `AI_WORKLOG.md`; Sümeyye reads `people/sumeyye/PROFILE.md` + `AI_WORKLOG.md`.

## Boundary and Sequence

No physical project hardware or accepted exact BOM currently exists. Current project development is simulation-only. Oğuzhan has not completed a hardware list/selection for manufacture; architecture categories are not inventory. Ahmet waits until Oğuzhan explicitly changes the canonical hardware state and delivers a revisioned exact BOM/datasheet/CAD/keep-out package. Only then does Ahmet lead the manufacturable canonical rover assembly and production process. Before that gate, any mechanical concept must be labeled generic/non-canonical/not-for-fabrication. Sümeyye works under Ahmet on explicitly assigned tasks.

The following is a future sequence that begins only after BOM freeze; it is not current completed work:

1. Ahmet's team produces native CAD, STEP/drawings, mass-property evidence, mounts and production outputs.
2. Oğuzhan imports reviewed exports into Xacro/URDF and Gazebo, and implements behavior plugins/adapters.
3. Handoff failures return to the owning team; nobody silently fixes the other team's authoritative source.
4. As-built measurements later update both CAD and the digital twin.

## Contract Use

- Coordinate convention is REP-103: +X forward, +Y left, +Z up.
- Mechanical proposes measured mount transforms but does not rename TF frames.
- One LiDAR, one front RGB camera, IMU, GNSS/RTK and encoder/vehicle hardware are current scope.
- One logical ground-detector head is current core. Before accepted hardware, only a generic parametric `not-for-fabrication` mount concept is allowed; after handoff, design must address head height/orientation, ground following, swept-path coverage, cable protection, service and breakaway/impact behavior.
- CAD appearance is not behavior simulation; every component also needs a Rover Core plugin/adapter/fault model.
- Raw detailed mesh and simplified collision mesh are separate deliverables.
- Every dimension/mass/inertia identifies datasheet, CAD-estimate, measured or simulation-only source.
- Beach cleaner, robot arm, 360/top camera and Drone Dock are not in the current CAD baseline. Ground detector is current scope but exact fabrication geometry remains BOM-gated.

## Git Delivery

For repository-managed CAD metadata, drawings manifests and handoff records, a clean session loads `origin/develop` and opens `feature/mechanical-*`. After review, the handoff commit reaches `origin/develop` so Rover Core and future AI chats use the same revision. Large/native CAD binary storage policy must be agreed before committing files. Mechanical work never pushes directly to `main`.

## Mandatory End-of-Task Record

Open/update `workspaces/mechanical/ACTIVE_TASK.md`. At completion update `STATUS.md`, append `WORKLOG.md`, and create a `HANDOFF.md` entry with BOM revision, native CAD revision, exports, units, coordinate origin, mass-property source, validation, open issues and exact recipient/next step. Prepend the detailed personal record to `people/ahmet_bagci/AI_WORKLOG.md` or `people/sumeyye/AI_WORKLOG.md` according to the real task owner; update both only for genuine joint ownership. State the AI tool separately, list changed files/artifacts, tests and inspections run/not run, Git delivery and TBDs. Cross-cutting changes update project status/decision records.
