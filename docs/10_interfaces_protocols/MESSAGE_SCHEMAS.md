# Message Schemas

Canonical MQTT registry version is `1.3.0` (W12 proposal GS-RTK-PREP-001, merged only after Rover Core approval: adds the retained `navigation_georeference` topic and an optional `gnss` quality object on WGS84 `telemetry_pose`; 1.2.0, 2026-12-03, added `mapping_cloud`, the thinned live 3D map, ADR "Canlı 3B Harita Yer İstasyonunda"); individual external payload schemas remain `1.0.0`. Examples live under `interfaces/examples/`.
Executable JSON Schemas live under `interfaces/schemas/`; every provider and consumer must pass `interfaces/tests/validate_examples.py`.

## Envelope

Required: `schema_version`, `message_id`, `rover_id`, `timestamp`, `data`.

## Coordinates

- Local: `coordinate_system=local_map`, `frame_id=map`, metres/radians.
- Global: `coordinate_system=wgs84`, decimal degrees and optional altitude metres.
- A message must not contain ambiguous generic `lat/x` aliases or silently convert one system to the other.

## Detection

Detection payload identifies source frame, model version, dataset version where known, class, confidence and pixel bounding box. Georeference is optional and must include method/quality; absent is better than invented.

## Status

Mission states are exactly `created`, `accepted`, `running`, `completed`, `failed`, `cancelled`. `sent` and `paused` are not v1 values. Adding a state is breaking behavior and requires ADR/schema/consumer updates.

Survey-specific detail uses `phase` (`mapping_boundary`, `surveying`, `replanning`, `partial`, etc.) without changing the generic mission-state enum. `partial` is a phase/completion outcome carried under generic completed/failed policy; consumers must read `completion_code` and area counters.

## Mine-Aware Survey

- `command_survey_area`: local `map` polygon and policy version; WGS84 polygons are currently rejected.
- `perception_ground_anomalies`: suspected indications with stable IDs, map position, uncertainty, confidence/evidence and observation count.
- `mission_survey_status`: requested/reachable/valid-scanned/degraded/unknown/unreachable areas and anomaly count.
- `navigation_survey_route`: explicitly classified candidate hazard-avoiding route, never a human-safe route certificate.

Full 3D point clouds and video never travel over MQTT. Their API/WebSocket/artifact transport is a future non-MQTT decision.

## Compatibility

Unknown optional fields may be ignored. Missing required fields or unsupported major schema versions are rejected and logged. Breaking changes bump major version and require ADR.

## GNSS quality and georeference (MQTT 1.3.0, W12)

- `telemetry_pose` (`wgs84` branch only) may carry `gnss`: `fix_type` (`none` | `single` | `dgps` | `rtk_float` | `rtk_fixed`, required inside `gnss`), optional `horizontal_accuracy_m`, `vertical_accuracy_m`, `satellites_used`, `correction_age_s`. UM982 GGA quality: 0 none, 1 single, 2 dgps, 5 rtk_float, 4 rtk_fixed; any other value -> leave `gnss` out. Absent `gnss` = unknown: consumers must not show or use the WGS84 pose.
- `navigation_georeference` (`rover/{rover_id}/navigation/georeference`, qos 1, retained, stale 30 s): `frame_id` `map`, `valid`, `method` (`none` | `sim_world_origin` | `gnss_alignment` | `surveyed`); when `valid`: `origin` (WGS84 of map 0,0), `map_x_heading_deg` (compass direction of map +x, 90 = east); optional `rms_m`, `pair_count`. Producers republish at least every 10 s while running.
- Read-only for the Ground Station: it draws the RTK position over the local map and reports the gap only when `fix_type` is `rtk_fixed` and the georeference is valid and fresh. WGS84 commands stay rejected; enabling them needs its own ADR.
