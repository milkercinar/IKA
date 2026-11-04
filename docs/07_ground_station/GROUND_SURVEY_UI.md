# Ground Survey UI and Backend Contract

Status: current Ground Station core design; Fake Rover first.

TURAN Ground'un altı ekranı, ürün hedefi ile mevcut v0.2 UI arasındaki ayrım, RTK ve düşük öncelikli parça 3B harita aktarımı [TURAN_GROUND_REQUIREMENTS.md](TURAN_GROUND_REQUIREMENTS.md) içindedir. Buradaki `SurveyArea` akışı mevcut frozen mantıksal contract'tır; modül-availability gating ve ek mission komutları ADR sonrası eklenir.

## Operator Flow

```text
draw local-map polygon -> backend validates -> MQTT command/survey_area
-> Gateway -> SurveyArea action -> status/anomaly/route updates
-> backend persists -> WebSocket view model -> layered map/3D view
```

## Required Layers

- 3D point/elevation product (transport method TBD; never raw point cloud over MQTT).
- 2.5D traversability.
- survey state: unknown, scanned-no-indication, degraded, suspected hazard, authority-confirmed states when externally supplied.
- suspected-hazard polygons with stable ID, uncertainty and evidence time.
- current/completed coverage path and candidate traversal route.
- rover pose, health, detector health, mission phase and progress.

`scanned_no_indication` must not use an unqualified “safe/cleared” label or reassuring all-green presentation. Every export/report includes mode, timestamps, map frame/georeference state, software/config revision and the statement that rover evidence is not land-clearance certification.

## Fake Rover Scenarios

The separate `rover_mock` provider supports deterministic scenario seeds for no indication, repeated anomaly, noisy/duplicate reading, degraded detector, localization loss, unreachable island, reconnect and cancellation. It consumes/publishes the exact `compatibility/mqtt_contract.yaml` topics and schemas; UI/business code does not branch on Fake/Gazebo/Physical.

## Persistence

Persist mission polygon, messages, anomaly revisions, survey summary, route revisions and provenance. Do not silently overwrite or delete a hazard event when confidence changes; append a revision/audit event. Credentials remain outside Git.
