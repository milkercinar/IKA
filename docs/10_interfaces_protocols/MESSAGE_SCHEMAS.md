# Message Schemas

Canonical MQTT registry version is `1.2.0` (2026-12-03: adds `mapping_cloud`, the thinned live 3D map, ADR "Canlı 3B Harita Yer İstasyonunda"); individual external payload schemas remain `1.0.0`. Examples live under `interfaces/examples/`.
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
