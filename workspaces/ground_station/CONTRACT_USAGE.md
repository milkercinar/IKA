# Ground Station Contract Usage

## Boundary

Ground Station uses MQTT + HTTP/WebSocket only. It never imports ROS messages, discovers DDS participants or knows ROS node names.

Current provider mode is `SIMULATION_ONLY`: Fake Rover and Gazebo Gateway. Physical is only a future adapter slot because no project hardware exists. Oğuzhan must explicitly update `docs/03_hardware/CURRENT_HARDWARE_STATE.md` before any physical-provider claim.

## Commands

- `rover/{rover_id}/command/navigate`
- `rover/{rover_id}/command/stop`
- `rover/{rover_id}/command/return_home`

## Subscriptions

- `rover/{rover_id}/telemetry/pose`
- `rover/{rover_id}/telemetry/status`
- `rover/{rover_id}/telemetry/battery`
- `rover/{rover_id}/perception/detections`
- `rover/{rover_id}/mission/status`

`compatibility/mqtt_contract.yaml` is the topic/QoS/retain/schema registry. `interfaces/schemas/` is executable truth and `interfaces/examples/` contains valid fixtures.

Pose v1 requires continuous `local_map` state. WGS84 is reserved/disabled until GNSS quality and georeference policy are accepted; UI/backend models keep coordinate systems explicit and separate.

## Adapter Rule

Backend exposes one `RoverTransport`/domain model. Source selection is config only: Fake Rover process, Gazebo Gateway or physical Gateway. UI routes, stores, view models and mission logic never branch on source. `runtime_mode` can be displayed but does not choose schemas.

## Fake Rover

The Fake Rover is a separate broker client that implements the rover side of the exact contract. It validates/deduplicates commands and publishes canonical mission/telemetry/detection messages. It does not call frontend internals.

## Memory Update

Every task names Zeynep or Baran as the actual human owner and closes with `ACTIVE_TASK`, `STATUS`, appended `WORKLOG`, applicable `HANDOFF`, plus a newest-first entry in `people/zeynep_cakir/AI_WORKLOG.md` or `people/baran_azabagaoglu/AI_WORKLOG.md`. Update both only for genuine joint ownership. Include AI tool vs human owner, routes/topics/schemas and files touched, mode tested, validations/not-run tests/failures, unresolved TBD and one next step. After review/test, integrate and push the feature and personal record to `origin/develop` so later macOS/Linux AI sessions load the same Fake/Gazebo/real contract. Daily work never targets `main`.
