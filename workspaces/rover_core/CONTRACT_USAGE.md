# Rover Core Contract Usage

TURAN'ın sabit platform + sabit otonomi + çıkarılabilir ön modül hedefi [ürün mimarisi](../../docs/00_overview/TURAN_PRODUCT_ARCHITECTURE.md), [sensör/GNSS](../../docs/03_hardware/TURAN_SENSOR_AND_GNSS_DESIGN.md) ve [modül standardı](../../docs/09_modules/module_standard.md) içindedir. Bu ürün hedefi mevcut aşağıdaki topic/TF sahibi tablosunu değiştirmez. Modül kimliği, heading, ek kamera ve yeni görev komutları için ADR + contract/parity testi gerekir; R1-R5 generic sim kanıtı bunları kapsamaz.

## Current Operating Gate

Authority: `docs/03_hardware/CURRENT_HARDWARE_STATE.md`.

Current mode is `SIMULATION_PRIMARY_PHYSICAL_PREINTEGRATION`. A partial chassis/drive/battery/compute/RC platform is `reported_present_unverified`; major sensors/detector/network remain absent. Software contracts stay Fake/Gazebo-first. Physical adapters/limits/transforms become active only with exact evidence and safety acceptance.

## Registries to Load

- Runtime/version: `compatibility/versions.yaml`, `host_profiles.yaml`, `runtime_profiles.yaml`.
- ROS/TF/QoS: `topic_contract.yaml`, `frames.yaml`, `qos_profiles.yaml`, `cyclonedds.xml`.
- Hardware unknowns: `hardware_interfaces.yaml`.
- External boundary: `mqtt_contract.yaml` and canonical Interface v1.

## Ownership Matrix

| Component | Consumes | Produces / owns |
| --- | --- | --- |
| sensor adapter | vendor/plugin data | canonical `/sensors/*` topics and sensor frames |
| localization | IMU, GNSS, wheel odometry, LiDAR as selected | `/localization/pose`, `/localization/odometry`; local EKF owns `odom -> base_link` |
| mapping | `/sensors/lidar/points`, `/sensors/lidar/scan`, localization | core `/mapping/points`; Nav products `/mapping/map` + `/mapping/traversability`; mode-selected owner of `map -> odom` |
| colorization | front image/info, LiDAR points, calibrated TF/time | core `/perception/lidar/colorized_points`; out-of-FOV points may remain uncolored |
| detector adapter | vendor/plugin data | `/sensors/ground_detector/reading`, `/sensors/ground_detector/status`; vendor raw protocol remains private |
| survey orchestration | local-map polygon, mapping, detector/anomaly evidence | `SurveyArea`, `/mapping/survey_state`, `/mission/survey_status` |
| hazard-aware planner | anomalies, traversability, survey state | `/mapping/hazard_zones`, `/navigation/survey_route`, Nav2 keep-out/replan |
| navigation | map, localization, Nav2 action goal | controller and behavior servers produce only `/cmd_vel_nav`; status adapter produces `/navigation/status` |
| local teleop | authorized operator input | `/cmd_vel_teleop`; never final `/cmd_vel` |
| command safety chain | Nav2/teleop candidates | mux -> selected -> smoother -> Collision Monitor -> final `/cmd_vel` |
| vehicle safety | final `/cmd_vel`, watchdog and hardware E-stop state | private actuator adapter, `/vehicle/status`, `/vehicle/battery` |
| Gateway ROS side | canonical ROS state/actions | exact MQTT v1 translation |

`scanned_no_indication` is evidence under a recorded policy, not safe/cleared land. `suspected_hazard` is not a confirmed mine. On indication create/update a keep-out and continue reachable coverage without per-event approval; no valid path means unreachable/partial, never a forced crossing.

Fake/Gazebo/physical source selection occurs below these logical interfaces. No environment-specific topic/frame alias is allowed.

## Validation

Check exact type, frame, QoS, one TF publisher, timestamp, `use_sim_time` in Gazebo, identity tuple and Gateway schema. Start Humble navigation through the project safe launch, not upstream `navigation_launch.py`; runtime acceptance must observe only `collision_monitor` on final `/cmd_vel`. Run schema test whenever Gateway payloads change.

Canonical ROS topics are global absolute. Do not add a launch namespace; personal isolation uses the registered domain/partition tuple. Humble Collision Monitor ignores stale observation sources, so `rover_vehicle` must independently refuse nonzero private actuation on stale final command or stale `/sensors/lidar/scan`. Physical motion is blocked until this gate, keyed-control/contactor/fusing/charge interlock and physical E-stop are accepted. Power/charge diagnostics reuse `/vehicle/status` and `/vehicle/battery`; two GNSS mounts and extra camera provisions do not create unapproved frames/topics.

For hardware/digital-twin tasks also check accepted BOM, Ahmet CAD handoff revision, Xacro/simulation revision and evidence source for mass/inertia/sensor parameters. Generic simulation values remain `simulation-only`.

## Memory Update

Every task closes with `ACTIVE_TASK`, `STATUS`, appended `WORKLOG`, applicable `HANDOFF`, cross-cutting project/ADR updates and a newest-first entry in the actual owner's person log resolved through `people/registry.yaml` (normally `people/oguzhan_elmas/AI_WORKLOG.md`). Include AI tool vs human owner, host/container versions, changed files, tests/not-run tests, unresolved TBD and next step. Follow `docs/04_software/GIT_WORKFLOW.md`: clean start from `origin/develop`, role feature branch, then tested integration/push to `origin/develop`. Record the integrated commit; never send normal work directly to `main`.
