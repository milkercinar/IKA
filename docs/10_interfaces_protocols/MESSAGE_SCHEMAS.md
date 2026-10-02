# Message Schemas

Canonical external schema version is `1.0.0`. Examples live under `interfaces/examples/`.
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

## Compatibility

Unknown optional fields may be ignored. Missing required fields or unsupported major schema versions are rejected and logged. Breaking changes bump major version and require ADR.
