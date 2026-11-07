# Canonical Gazebo Rover Specification

2026-11-04 ürün yönü: [TURAN modüler mimarisi](../00_overview/TURAN_PRODUCT_ARCHITECTURE.md) ve [sim doğrulama matrisi](../11_testing/TURAN_PRODUCT_VALIDATION.md). Şimdiki L1 Gazebo LiDAR 16 kanallı generic fixture'dır, Airy 96 modellemesi değildir; kamera tek ön frame'dir, panorama yoktur. Yeni ürünün ön-hemisfer FoV, modül tak/çıkar, kimlik/lock/health, değişken footprint ve çift GNSS heading davranışları ayrı sim dilimleri ve kabul deneyleri gerektirir. Ayrıntılı modeller/fiziksel eşdeğerlik ancak seçilmiş BOM/CAD ve ADR ile kurulur.

Status: Architecture Freeze v0.1.

There is one digital twin: the `rover_description` Xacro consumed by `rover_simulation` and physical bringup. No personal rover forks become authoritative.

A partial chassis/drive/compute platform is owner-reported present but unverified; no accepted full BOM or sensor correlation exists. The shared rover remains an L1 **simulation integration model** with generic sandbox values, canonical for interfaces/tests but not yet the fabrication twin. As Oğuzhan records evidence and Ahmet supplies reviewed CAD, the same model advances toward L2/L4 without creating personal forks.

## Platform

ROS 2 Humble on Jammy, Gazebo Fortress, CycloneDDS and ros_gz bridge. Use `use_sim_time=true`; one `/clock` per ROS domain.

## Required Model

- Tracked base with `base_link` and rigid `left_track`/`right_track` links (stadium-shaped collision). Locomotion uses Gazebo Fortress `TrackedVehicle` + `TrackController` (track surface velocity); no wheeled/skid-steer approximation (ADR 2026-10-09). Track surface motion requires the upstream DART 6.13 contact-surface build in `docker/Dockerfile.sim`; the stock Jammy DART 6.12 silently ignores it (ADR 2026-10-28). Generic sandbox dimensions are simulation-only.
- One 4D/3D LiDAR -> `lidar_link`.
- IMU -> `imu_link`.
- GNSS -> canonical `gnss_link`; two physical antenna mast positions are represented mechanically only after measured handoff, without inventing extra frames.
- Wheel/track odometry/encoders.
- Minimum one front RGB camera -> `camera_front_link` and optical frame, on a rigid common LiDAR-camera mast; core visible-point colorization output.
- One generic simulation-only ground detector -> `ground_detector_link`; exact physical head geometry/count/response TBD.
- Çoklu RGB/panorama ürün hedefidir; bugünkü frozen sim contract'ında ek kamera frame'i yoktur. Ek fiziksel provision ADR olmadan model frame'i olmaz.

Mass, inertia, track geometry, friction, sensor rates/noise/FOV/resolution, ground-detector response/swath/height and physical sensor transforms are TBD until selected, supplied by CAD/datasheet and later measured. Simulation assumptions must identify whether their source is placeholder, datasheet, CAD estimate or measurement.

Before the BOM/CAD handoff, all shared L1 envelope assumptions come from `config/simulation/sandbox_dimensions.yaml`. Since 2026-11-04 its outer envelope copies Oğuzhan's owner-reported as-is measurements (1.30 m × 0.772 m, hull 0.486 m); track/clearance/mass/mount values remain placeholders. That footprint is explicitly generic and simulation-only. Nav2 configuration may copy the polygon only where the consumer cannot import the common YAML; repository validation must detect drift. No personal Xacro, world or safety config may introduce a second temporary dimension source.

## CAD and Behavior Import

Mechanical owns native CAD/production drawings. Rover Core owns Xacro/URDF conversion, link/frame origins, simplified collision assets and Gazebo behavior. Each selected part maps to a BOM ID, CAD occurrence, Xacro link or non-geometric component record and a plugin/adapter/fault model where applicable. High-detail visual meshes are never assumed to be stable collision meshes.

## Required Outputs

The simulator adapter publishes the same names/types/frames as physical drivers, defined by Interface v1. Ground Station only sees the Gateway contract; changing Fake/Gazebo/Real mode must not rename outward interfaces.

## Minimum Acceptance

Model spawns; TF tree is connected; one clock; each core sensor including normalized synthetic ground-detector reading publishes with valid frame/time; 3D map and survey products are available; the Nav2/teleop command chain passes through selection/smoothing/collision monitoring before canonical `/cmd_vel`; vehicle watchdog is active; basic inert-target world supports repeatable survey-anomaly-replan-report scenario. Acceptance records BOM/CAD/simulation revision and fidelity level.

## Package Ownership

Description/Xacro is centralized in `rover_description`; worlds/plugins in `rover_simulation`; integrated launches in `rover_bringup`. Experimental personal assets remain outside the canonical package until reviewed.
