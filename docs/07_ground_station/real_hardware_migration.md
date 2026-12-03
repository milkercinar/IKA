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

## Ground Station side (W10, GS-GATEWAY-ENDPOINT-001)

The Ground Station switches provider with one endpoint file, no code change: `GS_GATEWAY=fake|gazebo|physical` reads `ground_station/gateways/<name>.env` (rules: `ground_station/gateways/README.md`).

1. Rover Core gives the physical values (all TBD today): broker host/port on the private field network, TLS CA or plain, Ground Station user/password, physical `ROVER_ID`, camera WHEP address after the video ADR.
2. Copy `physical.env.example` to `physical.env` (git-ignored) and fill them in. An empty host refuses to start.
3. Run `gateway_check.py check` with `GS_GATEWAY=physical`: network, login, rover heard (`runtime_mode: real`), video. It sends no command.
4. Start the backend with `GS_GATEWAY=physical`. Motion commands stay blocked in the Ground Station (`409 PHYSICAL_MOTION_BLOCKED`, Stop always allowed) until the electrical/vehicle safety acceptance; then `GS_PHYSICAL_MOTION=allowed` in the shell.
5. Run steps 2-5 of the acceptance above and record them under `EXP_GCS_###`.

The one-computer rehearsal of this switch (TLS + password broker, Fake Rover) is `EXP_GCS_007`.
