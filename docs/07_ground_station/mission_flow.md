# Mission Flow

Besides single-pose navigation, current core supports a bounded area survey: UI polygon -> backend/schema validation -> MQTT `command/survey_area` -> Gateway `SurveyArea` action -> coverage/3D map/anomaly keep-out/replan -> survey status, anomaly and candidate route back to UI. The rover does not wait for per-indication approval when a permitted alternate path exists; no-route/degraded conditions are explicit partial/failed outcomes.

## Target Selection

```text
UI explicitly selects local_map x/y or WGS84 latitude/longitude
-> FastAPI validates command_navigate.schema.json
-> MQTT rover/{rover_id}/command/navigate
-> Rover Gateway validates schema/version/message_id
-> Nav2 NavigateToPose
-> mission status returns through MQTT and WebSocket
```

Local and WGS84 fields are never mixed. Conversion is allowed only when a documented georeference exists.

## Mission JSON

- Local example: [mission_navigate.json](../../interfaces/examples/mission_navigate.json)
- WGS84 example: [mission_navigate_wgs84.json](../../interfaces/examples/mission_navigate_wgs84.json)
- Schema: [command_navigate.schema.json](../../interfaces/schemas/command_navigate.schema.json)

## Canonical v1 Mission States

- `created`
- `accepted`
- `running`
- `completed`
- `failed`
- `cancelled`

`sent` and `paused` are not v1 mission states. MQTT delivery status is transport state, not mission state. Fake, Gazebo and real providers must emit the same enum.

