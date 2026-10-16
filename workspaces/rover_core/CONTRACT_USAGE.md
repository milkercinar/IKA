# Rover Core Contract Usage

## Current Operating Gate

Current mode is `SIMULATION_ONLY`; no selected/ordered/received/verified project hardware exists. All current sensors, vehicle dynamics, limits and transforms are simulation placeholders unless explicitly sourced otherwise. A future requirement list is not inventory. Hardware adapters and physical claims remain inactive until Oğuzhan updates `docs/03_hardware/CURRENT_HARDWARE_STATE.md` and exact evidence.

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

Canonical ROS topics are global absolute. Do not add a launch namespace; personal isolation uses the registered domain/partition tuple. Humble Collision Monitor ignores stale observation sources, so `rover_vehicle` must independently refuse nonzero private actuation on stale final command or stale `/sensors/lidar/scan`. Physical motion is blocked until this gate and the physical E-stop are accepted.

For hardware/digital-twin tasks also check accepted BOM, Ahmet CAD handoff revision, Xacro/simulation revision and evidence source for mass/inertia/sensor parameters. Generic simulation values remain `simulation-only`.

## Memory Update

Every task closes with `ACTIVE_TASK`, `STATUS`, appended `WORKLOG`, applicable `HANDOFF`, cross-cutting project/ADR updates and a newest-first entry in the actual owner's person log resolved through `people/registry.yaml` (normally `people/oguzhan_elmas/AI_WORKLOG.md`). Include AI tool vs human owner, host/container versions, changed files, tests/not-run tests, unresolved TBD and next step. Follow `docs/04_software/GIT_WORKFLOW.md`: clean start from `origin/develop`, role feature branch, then tested integration/push to `origin/develop`. Record the integrated commit; never send normal work directly to `main`.
