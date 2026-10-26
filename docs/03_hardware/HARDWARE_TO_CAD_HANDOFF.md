# Hardware to CAD Handoff

Owner of mechanical output: Ahmet Bağcı, Mechanical Lead. Sümeyye Sultan Çetinkaya and future mechanical members work under this area.

## Input Package to Mechanical

The partial physical platform permits an `as-is` handoff now for the reported-present chassis, motors/drivers, battery, Jetson, FlySky system and ESP32-class stock. Each occurrence records photo/nameplate evidence, measured envelope/mount, state and uncertainty; unverified identity is never silently treated as an accepted part. Major sensors and external electrical components remain parametric/TBD until selected/received evidence exists. Every exact component handoff includes datasheet, STEP/native CAD when available, mounting drawing, keep-out/cable/thermal constraints, antenna/FOV constraints and service needs.

Nisa reviews the external keyed-control/contact/fuse/E-stop/charge-port/interlock envelope, connector access, sealing and cable routes. The LiDAR-camera handoff includes common datum, FOV/occlusion, cable retention and remove/reinstall repeatability. GNSS handoff includes two onboard antenna mast positions and measured baseline; receiver/heading role remains TBD. Communication gets a separate mast/feed-through. Ground-detector handoff includes head/controller topology, height/orientation, swath evidence, ground following/breakaway and service/calibration access.

No canonical rover assembly is frozen from a product photo, approximate marketplace listing or AI-generated dimension.

## Mechanical Deliverables

- Native parametric CAD source and assembly revision.
- Neutral STEP export for review/manufacturing exchange.
- Visual mesh export and a separate simplified collision-mesh proposal.
- REP-103-aligned assembly coordinate convention: +X forward, +Y left, +Z up.
- Chassis dimensions, track contact geometry, wheel/sprocket information and ground clearance.
- Per-link mass, center of mass and inertia evidence where known.
- Selected component mounts, fasteners, keep-out zones, cable routes, cooling and service access.
- External service panel drawing for key switch, E-stop and protected charge port; contactor/fuse/power-distribution internal accessibility.
- Rigid LiDAR-camera mast datums, two GNSS antenna mast positions/baseline, and separate communication mast/feed-through.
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
