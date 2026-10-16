# Mechanical Contract Usage

## Current Operating Gate

Current project mode is `SIMULATION_ONLY`; no accepted exact BOM or physical hardware exists. Canonical fabrication CAD is not active. Any pre-gate concept is generic/non-canonical/not-for-fabrication, and the gate changes only after Oğuzhan updates `docs/03_hardware/CURRENT_HARDWARE_STATE.md`.

## Inputs

- Accepted `config/hardware/bom.yaml` revision and exact component datasheets/CAD/mount constraints.
- Current scope and sensor set from `AI_CONTEXT.md`.
- Ground-detector requirement/envelope evidence from `docs/03_hardware/GROUND_DETECTOR_REQUIREMENTS.md`; until accepted hardware, only generic parametric `not-for-fabrication` concepts.
- REP-103 axes and fixed frame names from `compatibility/frames.yaml`.
- Electrical envelopes/constraints only after Nisa Koyak's revisioned electrical review; no-hardware placeholders remain explicitly TBD.

## Outputs

- Native CAD + STEP/drawing revision.
- Visual mesh and separately simplified collision-mesh exports.
- Dimensions, mount transforms, mass/CoG/inertia evidence and component occurrence table.
- Production/as-built revision and deviations.
- Updated `config/mechanical/cad_handoff.yaml` and a handoff to Rover Core.
- Detector head height/orientation, swept-path coverage, ground-following/breakaway, cable protection and service evidence when that task is activated.

Mechanical files never introduce ROS topic/frame aliases, guess missing product dimensions or claim simulated behavior from CAD alone. Rover Core owns Xacro/URDF, plugins/bridges and behavior; Mechanical owns source CAD and production geometry. Cross-boundary issues use `HANDOFF.md`.

Repository-managed task records and revision manifests follow `docs/04_software/GIT_WORKFLOW.md`: start from `origin/develop`, work on `feature/mechanical-*`, then review/merge/push to `origin/develop` and record the integrated commit. Never push normal mechanical work directly to `main`.

Every task also resolves the real human owner through `people/registry.yaml` and prepends a detailed record to `people/ahmet_bagci/AI_WORKLOG.md` or `people/sumeyye/AI_WORKLOG.md`; update both only for genuine joint ownership. The record separates the AI tool from the human owner and includes CAD/BOM revisions, artifacts/files, inspections/tests run and not run, Git delivery, open TBDs and the next handoff/action.
