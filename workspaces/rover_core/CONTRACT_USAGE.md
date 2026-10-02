# Rover Core Contract Usage

## Registries to Load

- Runtime/version: `compatibility/versions.yaml`, `host_profiles.yaml`, `runtime_profiles.yaml`.
- ROS/TF/QoS: `topic_contract.yaml`, `frames.yaml`, `qos_profiles.yaml`, `cyclonedds.xml`.
- Hardware unknowns: `hardware_interfaces.yaml`.
- External boundary: `mqtt_contract.yaml` and canonical Interface v1.

## Ownership Matrix

| Component | Consumes | Produces / owns |
| --- | --- | --- |
| sensor adapter | vendor/plugin data | canonical `/sensors/*` topics and sensor frames |
| localization | IMU, GNSS, wheel odometry, LiDAR as selected | `/localization/pose`, `/localization/odometry`, assigned TF |
| mapping | LiDAR/localization | `/mapping/map` and/or `/mapping/points` per selected stack |
| navigation | map, localization, Nav2 action goal | `/cmd_vel`, `/navigation/status` |
| vehicle safety | `/cmd_vel`, E-stop/watchdog state | actuator adapter, `/vehicle/status`, `/vehicle/battery` |
| Gateway ROS side | canonical ROS state/actions | exact MQTT v1 translation |

Fake/Gazebo/physical source selection occurs below these logical interfaces. No environment-specific topic/frame alias is allowed.

## Validation

Check exact type, frame, QoS, one TF publisher, timestamp, `use_sim_time` in Gazebo, identity tuple and Gateway schema. Run schema test whenever Gateway payloads change.

## Memory Update

Every task closes with `ACTIVE_TASK`, `STATUS`, appended `WORKLOG`, applicable `HANDOFF`, and cross-cutting project/ADR updates. Include host/container versions, changed files, tests, unresolved TBD and next step.
