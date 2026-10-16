# Hardware to CAD Handoff

Owner of mechanical output: Ahmet Bağcı, Mechanical Lead. Sümeyye and future mechanical members work under this area.

## Input Package to Mechanical

This is a future gated handoff; it has not happened. There is currently no physical hardware, accepted exact BOM or production-ready input package. After Oğuzhan explicitly activates the hardware phase and a BOM is frozen, Oğuzhan coordinates the revision containing exact selected parts. For every future physical component, the handoff includes approved datasheet, STEP/native CAD when legally available, mounting drawing, keep-out/cable/thermal constraints, antenna/FOV constraints and service needs. Ground-detector handoff additionally includes head/controller topology, required height/orientation, effective swath evidence, ground-following/breakaway needs, cable protection and service/calibration access. Electrical power/safety/EMI fields require Nisa Koyak's review.

No canonical rover assembly is frozen from a product photo, approximate marketplace listing or AI-generated dimension.

## Mechanical Deliverables

- Native parametric CAD source and assembly revision.
- Neutral STEP export for review/manufacturing exchange.
- Visual mesh export and a separate simplified collision-mesh proposal.
- REP-103-aligned assembly coordinate convention: +X forward, +Y left, +Z up.
- Chassis dimensions, track contact geometry, wheel/sprocket information and ground clearance.
- Per-link mass, center of mass and inertia evidence where known.
- Selected component mounts, fasteners, keep-out zones, cable routes, cooling and service access.
- BOM revision link and a component-to-CAD occurrence table.
- Drawing/production package and later `as-built` deviations.

## Rover Core Import

Ahmet's CAD remains the mechanical design source. Oğuzhan/Rover Core owns conversion into `rover_description` Xacro/URDF, TF frames, simplified collision geometry, Gazebo plugins/bridges and ROS contracts. Raw high-detail CAD is not used directly as collision geometry when it harms real-time simulation.

Every import records:

- CAD revision and BOM revision.
- Export unit and scale.
- Mesh origin/orientation and target link.
- Visual versus collision asset.
- Mass/inertia source: datasheet, CAD estimate, measured or simulation-only.
- Deviations introduced for simulation performance.

## Acceptance and Return Loop

Rover Core checks link origins, scale, connected TF, collision stability, mass/inertia validity and sensor visibility. Problems return to Mechanical through `workspaces/mechanical/HANDOFF.md`; they are not silently repaired in a personal CAD fork. After fabrication, measured/as-built values update CAD and digital twin with a new revision.
