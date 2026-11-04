# Mechanical Contract Usage

TURAN fiziksel yönü [sensör/GNSS](../../docs/03_hardware/TURAN_SENSOR_AND_GNSS_DESIGN.md) ve [çıkarılabilir ön modül](../../docs/09_modules/module_standard.md) standartlarıyla genişledi. Airy 96 öne yatay kısa rijit mast ve UM982 ön/arka merkez baseline **aday yerleşim**; FoV/kör alan, modül kilidi, connector hacmi ve değişen CoG/footprint revizyonlu CAD/ölçüm girdisidir, konsept görsel kesin ölçü değildir. Nisa ile güç/CAN/kilit; Oğuzhan ile sim/TF; İlker/Baran ile kamera datumları birlikte gözden geçirilir.

## Current Operating Gate

Authority: `docs/03_hardware/CURRENT_HARDWARE_STATE.md`.

Current mode is `SIMULATION_PRIMARY_PHYSICAL_PREINTEGRATION`. Reported-present chassis/drive/battery/compute/RC parts may enter revisioned as-is measurement/CAD; their identity remains unverified. Absent sensors and electrical components use parametric `TBD/not-for-fabrication` envelopes until accepted evidence.

## Inputs

- Current `config/hardware/bom.yaml`, as-is measurement/photo/nameplate evidence and exact component datasheets/CAD where available.
- Current scope and sensor set from `AI_CONTEXT.md`.
- Ground-detector requirement/envelope evidence from `docs/03_hardware/GROUND_DETECTOR_REQUIREMENTS.md`; until accepted hardware, only generic parametric `not-for-fabrication` concepts.
- REP-103 axes and fixed frame names from `compatibility/frames.yaml`.
- Nisa Koyak's revisioned external panel, key/contactor/fuse/E-stop/charge-interlock, cable/coax/EMI/sealing constraints; absent placeholders remain TBD.

## Outputs

- Native CAD + STEP/drawing revision.
- Visual mesh and separately simplified collision-mesh exports.
- Dimensions, mount transforms, mass/CoG/inertia evidence and component occurrence table.
- Production/as-built revision and deviations.
- Updated `config/mechanical/cad_handoff.yaml` and a handoff to Rover Core.
- Detector head height/orientation, swept-path coverage, ground-following/breakaway, cable protection and service evidence when that task is activated.
- Rigid LiDAR-camera mast datums/FOV/reinstall repeatability, two GNSS mast points/baseline and separate communication mast/feed-through.

Mechanical files never introduce ROS topic/frame aliases, guess missing product dimensions or claim simulated behavior from CAD alone. Rover Core owns Xacro/URDF, plugins/bridges and behavior; Mechanical owns source CAD and production geometry. Cross-boundary issues use `HANDOFF.md`.

Repository-managed task records and revision manifests follow `docs/04_software/GIT_WORKFLOW.md`: start from `origin/develop`, work on `feature/mechanical-*`, then review/merge/push to `origin/develop` and record the integrated commit. Never push normal mechanical work directly to `main`.

Every task also resolves the real human owner through `people/registry.yaml` and prepends a detailed record to `people/ahmet_bagci/AI_WORKLOG.md` or `people/sumeyye/AI_WORKLOG.md`; update both only for genuine joint ownership. The record separates the AI tool from the human owner and includes CAD/BOM revisions, artifacts/files, inspections/tests run and not run, Git delivery, open TBDs and the next handoff/action.
