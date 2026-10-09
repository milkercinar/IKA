# Mechanical Contract Usage

## Inputs

- Accepted `config/hardware/bom.yaml` revision and exact component datasheets/CAD/mount constraints.
- Current scope and sensor set from `AI_CONTEXT.md`.
- REP-103 axes and fixed frame names from `compatibility/frames.yaml`.
- Electrical envelopes/constraints only after future electrical-owner review.

## Outputs

- Native CAD + STEP/drawing revision.
- Visual mesh and separately simplified collision-mesh exports.
- Dimensions, mount transforms, mass/CoG/inertia evidence and component occurrence table.
- Production/as-built revision and deviations.
- Updated `config/mechanical/cad_handoff.yaml` and a handoff to Rover Core.

Mechanical files never introduce ROS topic/frame aliases, guess missing product dimensions or claim simulated behavior from CAD alone. Rover Core owns Xacro/URDF, plugins/bridges and behavior; Mechanical owns source CAD and production geometry. Cross-boundary issues use `HANDOFF.md`.

Repository-managed task records and revision manifests follow `docs/04_software/GIT_WORKFLOW.md`: start from `origin/develop`, work on `feature/mechanical-*`, then review/merge/push to `origin/develop` and record the integrated commit. Never push normal mechanical work directly to `main`.
