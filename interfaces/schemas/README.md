# Interface Schemas

These JSON Schema 2020-12 files are executable authority for Gateway/MQTT payload version 1.0.0. Topic-to-schema mapping is frozen in `compatibility/mqtt_contract.yaml`.

Rules:

- Producers validate before publish; consumers validate before use.
- Unsupported major versions, mixed coordinates and unknown required fields are rejected.
- Commands are deduplicated by `message_id` and never executed from retained messages.
- A breaking field/state/meaning change requires ADR and major schema bump.
- Update schema, example, Fake Rover, Gateway, Ground Station and tests in the same change.

Run from repository root:

```bash
python3 interfaces/tests/validate_examples.py
```
