# Ahmet Bağcı Mechanical Team — Onboarding

**Yetki:** Ahmet ve ekibi kendi CAD, ölçüm, montaj tasarımı ve üretim hazırlık kararlarını kaptanın günlük onayını beklemeden alır; Nisa/Rover Core'a revizyonlu handoff verir. Fiziksel üretim/harcama ve güvenlik kabulü ayrı kapıdır. [Karar yetkisi](DECISION_AUTHORITY.md).

Lead: Ahmet Bağcı. Team member: Sümeyye Sultan Çetinkaya. Future members are added by the project team and named in each task.

## TURAN mekanik ürün handoff'u (2026-11-04)

[Ürün mimarisi](../00_overview/TURAN_PRODUCT_ARCHITECTURE.md), [Airy/UM982/RGB tasarımı](../03_hardware/TURAN_SENSOR_AND_GNSS_DESIGN.md) ve [ön modül standardı](../09_modules/module_standard.md) tasarım girdisidir; konsept görselleri CAD veya ölçü değildir. Ahmet/Sümeyye mevcut şasinin as-is ölçüleriyle revizyonlu **sabit** ana platform ve kısa, rijit, üst-ön, öne yarımküre bakan Airy aday taşıyıcısı çizer. Ayrı ön modül bağlantısı için hizalama/kilit/kilit algısı, değişen kütle merkezi/footprint, servis sökümü ve güç/CAN konektör hacmi gerekir. Ön/arka uzunlamasına iki GNSS anteni için ölçülebilir baseline, açık sky view ve kablo koruması tasarlanır; iki anten iki RTK istasyonu değildir. Çoklu RGB/panorama yalnız lens/FoV, örtüşme ve kalibrasyon kanıtı sonrası dondurulur. Her modülün LiDAR görüşünü kapatıp kapatmadığını CAD ray trace ile Oğuzhan'a; güç/kilit/kablo gereksinimini Nisa'ya; kamera datumlarını İlker/Baran'a revisioned handoff olarak verin. Exact Airy/UM982/mount/modül boyutları `not-for-fabrication` ve TBD kalır; robot kol mevcut SDP üretimi değildir.

## Mandatory Read Order

Read `AI_CONTEXT.md`, `AGENTS.md`, `PROJECT_STATUS.md`, `docs/03_hardware/CURRENT_HARDWARE_STATE.md`, System Architecture, `HARDWARE_SELECTION_AND_BOM.md`, `GROUND_DETECTOR_REQUIREMENTS.md`, `HARDWARE_TO_CAD_HANDOFF.md`, Gazebo Rover Spec, Digital Twin Fidelity Plan, survey role/safety docs, `compatibility/frames.yaml`, `config/hardware/bom.yaml`, `config/mechanical/cad_handoff.yaml`, then `workspaces/mechanical/` records. Resolve the actual owner in `people/registry.yaml`: Ahmet reads `people/ahmet_bagci/PROFILE.md` + `AI_WORKLOG.md`; Sümeyye reads `people/sumeyye/PROFILE.md` + `AI_WORKLOG.md`.

## Boundary and Sequence

The tracked chassis, mounted motors/drivers, battery, Jetson, FlySky i6 system and ESP32-class parts are owner-reported present but unverified. Ahmet may begin a revisioned `as-is` measurement/CAD baseline for these parts. Major sensors and external electrical components remain absent/TBD, so their envelopes/interfaces stay parametric and `not-for-fabrication` until evidence arrives. Sümeyye Sultan Çetinkaya works under Ahmet on explicitly assigned tasks.

The controlled sequence is:

1. Ahmet's team surveys the existing tank, then produces native CAD, STEP/drawings, mass-property evidence, mounts and production outputs by revision.
2. Oğuzhan imports reviewed exports into Xacro/URDF and Gazebo, and implements behavior plugins/adapters.
3. Handoff failures return to the owning team; nobody silently fixes the other team's authoritative source.
4. As-built measurements later update both CAD and the digital twin.

## Contract Use

- Coordinate convention is REP-103: +X forward, +Y left, +Z up.
- Mechanical proposes measured mount transforms but does not rename TF frames.
- One LiDAR, minimum front RGB camera, IMU, GNSS/RTK and encoder/vehicle hardware are current scope. The LiDAR and camera share a rigid/repeatable calibration mast with common datum, non-occluding FOV and protected cable routes.
- Provide two onboard GNSS/RTK antenna mast positions with measurable baseline/open-sky view and a separate communication mast/feed-through. Receiver roles and extra ROS frames remain TBD.
- Provide an external service panel for keyed switch, E-stop, protected charge port and service access; coordinate all clearances/sealing/labels with Nisa.
- One logical ground-detector head is current core. Before accepted hardware, only a generic parametric `not-for-fabrication` mount concept is allowed; after handoff, design must address head height/orientation, ground following, swept-path coverage, cable protection, service and breakaway/impact behavior.
- CAD appearance is not behavior simulation; every component also needs a Rover Core plugin/adapter/fault model.
- Raw detailed mesh and simplified collision mesh are separate deliverables.
- Every dimension/mass/inertia identifies datasheet, CAD-estimate, measured or simulation-only source.
- Beach cleaner, robot arm and Drone Dock are not in current CAD. Additional camera mounting provisions may be parametric, but no 360/top-camera count is frozen and no extra ROS frame follows automatically. Ground detector is current scope but exact fabrication geometry remains BOM-gated.

## Git Delivery

For repository-managed CAD metadata, drawings manifests and handoff records, a clean session loads `origin/develop` and opens `feature/mechanical-*`. After review, the handoff commit reaches `origin/develop` so Rover Core and future AI chats use the same revision. Large/native CAD binary storage policy must be agreed before committing files. Mechanical work never pushes directly to `main`.

## Mandatory End-of-Task Record

Open/update `workspaces/mechanical/ACTIVE_TASK.md`. At completion update `STATUS.md`, append `WORKLOG.md`, and create a `HANDOFF.md` entry with BOM revision, native CAD revision, exports, units, coordinate origin, mass-property source, validation, open issues and exact recipient/next step. Prepend the detailed personal record to `people/ahmet_bagci/AI_WORKLOG.md` or `people/sumeyye/AI_WORKLOG.md` according to the real task owner; update both only for genuine joint ownership. State the AI tool separately, list changed files/artifacts, tests and inspections run/not run, Git delivery and TBDs. Cross-cutting changes update project status/decision records.
