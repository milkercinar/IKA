# Real Hardware Migration

Migration replaces the provider behind the Gateway contract:

```text
rover_mock -> Gazebo rover_gateway -> physical rover_gateway
```

Ground Station retains the same command topics, telemetry topics, JSON Schemas, mission enum, local/WGS84 semantics and WebSocket/domain view models. It does not add a hardware-specific route or payload.

Acceptance:

1. Stop Fake Rover; start Gazebo/physical Gateway with the intended `ROVER_ID`.
2. Run the same schema/contract test fixtures.
3. Run navigate, stop, return-home, telemetry, detection, stale/reconnect and mission-result tests.
4. Confirm no frontend/backend schema or business-logic modification was required.
5. Record mode, commit, versions, latency/continuity and failures under `EXP_GCS_###`.

Video endpoint implementation may change between providers, but remains WebRTC/RTSP outside MQTT.
