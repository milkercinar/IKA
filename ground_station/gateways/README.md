# Gateway endpoints (W10, GS-GATEWAY-ENDPOINT-001)

The Ground Station talks to exactly one Rover Gateway over MQTT. Fake Rover, Gazebo
`rover_gateway` and the physical `rover_gateway` speak the same contract, so moving
between them changes **only an address**. Each address lives in one small file here:

| File | Committed? | What |
| --- | --- | --- |
| `fake.env` | yes | Fake Rover on this computer (127.0.0.1:1883, MediaMTX test picture) |
| `gazebo.env.example` -> `gazebo.env` | example only | Gazebo on the shared Linux sim machine over Tailscale |
| `physical.env.example` -> `physical.env` | example only | Physical rover on the private field network (W11) |
| `<name>.env` | no (git-ignored) | any other endpoint, e.g. `physical-field.env` |

Choose one when starting the backend (repository root `.env` can also hold `GS_GATEWAY=<name>`):

```text
GS_GATEWAY=gazebo uv run --locked gs-backend      # from ground_station/backend
```

Rules (enforced by `gs_backend/config.py`, tested in `tests/test_gateway.py`):

- Order, strongest first: shell variables > the endpoint file > the repository `.env`.
  When an endpoint is chosen, `.env`'s broker and video values are ignored, so a
  `MQTT_HOST=localhost` left in `.env` can never leak into the physical endpoint.
- An endpoint file may only hold address keys: `ROVER_ID`, `MQTT_HOST`, `MQTT_PORT`,
  `MQTT_USERNAME`, `MQTT_PASSWORD`, `MQTT_TLS`, `MQTT_CA_FILE`, `MQTT_TLS_INSECURE`,
  `VIDEO_TRANSPORT`, `GS_VIDEO_URL`. Anything else stops the start with a message.
- An empty `MQTT_HOST` stops the start: an unknown address is never guessed (physical is TBD).
- TLS: `MQTT_TLS=true` (default port then 8883), `MQTT_CA_FILE` = the lab/field CA
  (absolute or relative to the repository root; empty = the system's trusted CAs).
  `MQTT_TLS_INSECURE=true` only skips the host-name check for a self-signed lab broker.
  Broker auth/TLS deployment itself is still TBD for the team (interface doc: configured, not hardcoded).
- **Physical motion lock**: if the endpoint name starts with `physical`, or the rover
  reports `runtime_mode: real`, navigate / survey / return-home (also an approved draft)
  get `409 PHYSICAL_MOTION_BLOCKED` and nothing is published. **Stop is never blocked.**
  After the electrical/vehicle safety acceptance start the backend with
  `GS_PHYSICAL_MOTION=allowed` in the shell; it is ignored in `.env` and refused in
  endpoint files, so it is never left on by accident. The rover side keeps its own gates.

Before the first connection to a new Gateway, check it without sending any command:

```text
GS_GATEWAY=physical uv run --project ground_station/backend python ground_station/tools/gateway_check.py check
```

It checks: endpoint file -> network reach -> MQTT login (password/TLS) -> rover heard
(`telemetry/status`, `runtime_mode`) -> video address, and with `--backend http://127.0.0.1:8000`
that the running backend uses the same Gateway. `gateway_check.py rehearsal` proves the
switch on one computer (TLS + password broker, Fake Rover): EXP_GCS_007.

What Rover Core must give for `physical.env` (all TBD today): broker host/port on the
field network, TLS CA (or plain), user/password for the Ground Station, the physical
`ROVER_ID`, and the camera's WHEP address once the video ADR is decided.
