# Interfaces

Canonical human-readable contract: `docs/10_interfaces_protocols/ROVER_COMMUNICATION_INTERFACE_V1.md`. Machine registries: `compatibility/topic_contract.yaml`, `frames.yaml` and `qos_profiles.yaml`.

`schemas/` contains canonical JSON Schema 2020-12 files; `examples/` contains valid MQTT payloads; `tests/validate_examples.py` validates every example plus negative mixed-coordinate and mission-state cases. Fake/Gazebo/Physical use these exact schemas. Frontend-only or simulator-only formats are forbidden.
