# Shared Integration Contract Usage

Use this area only with one named coordinator. Shared changes include canonical architecture/interface docs, `compatibility/`, `interfaces/`, cross-package bringup and end-to-end tests.

An interface change updates together: ADR, canonical uppercase contract, machine-readable ROS/TF/QoS/MQTT registry, JSON Schemas/examples, Fake Rover, consumers and contract tests. Partial updates are not accepted.

Integration uses profile `integration` from `runtime_profiles.yaml`. Results are logged here and in each participating role workspace.
