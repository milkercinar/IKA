# Interface Schemas

These JSON Schema 2020-12 files are executable authority for Gateway/MQTT payload version 1.0.0. Topic-to-schema mapping is frozen in MQTT registry 1.3.0 at `compatibility/mqtt_contract.yaml` (1.3.0 adds `navigation_georeference` and the optional WGS84 `gnss` quality, W12 proposal; 1.2.0 added `mapping_cloud`, ADR 2026-12-03); additive registry releases do not silently mutate existing payloads.

Rules:

- Producers validate before publish; consumers validate before use.
- Unsupported major versions, mixed coordinates and unknown required fields are rejected.
- Commands are deduplicated by `message_id` and never executed from retained messages.
- A breaking field/state/meaning change requires ADR and major schema bump.
- Update schema, example, Fake Rover, Gateway, Ground Station and tests in the same change.
- Mine-aware survey schemas use `suspected_hazard` and explicit candidate-route language. Do not add `safe`, `cleared`, `mine_free` or confirmed-mine claims without an externally governed authority workflow and ADR.

Run from repository root:

```bash
python3 interfaces/tests/validate_examples.py
```
