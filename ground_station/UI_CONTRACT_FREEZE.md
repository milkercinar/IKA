# Ground Station UI contract freeze (W10, 2026-12)

deadlines.pdf W10 (Ground Station): "31 Aralık'a kadar UI/backend/broker şemalarını, demo ve
testleri dondur" and "Fiziksel Gateway'e geçiş için endpoint konfigürasyonu; UI contract
değişmesin". This page lists what the screen relies on. From here on it changes only for a
bug fix or an accepted ADR, and `backend/tests/test_ui_contract.py` fails on purpose when it
changes, so the change has to be written down here in the same PR.

## Frozen

- **Wire contract (not owned by the Ground Station):** MQTT registry `compatibility/mqtt_contract.yaml`
  1.2.0 (was 1.1.0 at the freeze; see "Additive changes"), payload schemas `interfaces/schemas/` 1.0.0.
  The Ground Station only reads them.
- **HTTP routes** (`ground_station/backend/README.md` has the bodies and answers):
  `GET /api/health`, `GET /api/rover`, `GET /api/missions`, `POST /api/missions/navigate`,
  `POST /api/missions/survey`, `POST /api/missions/{mission_id}/stop`, `POST /api/missions/return_home`,
  `GET /api/missions/{mission_id}/report.csv`, `GET /api/missions/{mission_id}/report.pdf`,
  `GET /api/cloud`, `GET /api/cloud/{name}`, `GET /api/map/live`, `GET /api/bags`, `GET /api/bags/{bag_name}/files/{filename}`,
  `GET /api/hardware`, `GET /api/gnss`, `GET /api/video`, `GET /api/gateway`, `POST /api/drafts`,
  `GET /api/drafts`, `POST /api/drafts/{draft_id}/approve`, `POST /api/drafts/{draft_id}/reject`,
  `GET /api/events`.
- **WebSocket `/ws`:** first `snapshot` (`snapshot`, `events`), then `rover_message`, `command_sent`,
  `broker`, `event`.
- **Top-level fields** of `/api/health`, `/api/rover` and `/api/gateway` (pinned in the test).
- **Error codes:** `SCHEMA_INVALID`, `POLYGON_INVALID`, `BROKER_DISCONNECTED`, `GNSS_FIX_LOW`,
  `WGS84_DISABLED`, `PHYSICAL_MOTION_BLOCKED`, `DRAFT_NOT_FOUND`, `DRAFT_NOT_READY`,
  `DRAFT_ALREADY_DECIDED`, `DRAFT_EXPIRED`, `CLOUD_FILE_NOT_FOUND`, `BAG_FILE_NOT_FOUND`, `MISSION_NOT_FOUND`.
- **Configuration keys:** repository `.env` (`ROVER_ID`, `MQTT_*`, `GS_*`, `VIDEO_TRANSPORT`) and the
  Gateway endpoint files (`ground_station/gateways/README.md`).

## Additive changes after the freeze

- **W14 (GS-HANDOFF-001):** every event object (`GET /api/events`, `/ws` `event`, `events.jsonl`) gets a
  `source` field: `fake` / `gazebo` / `physical` / `unknown` (the rover's runtime_mode, else the Gateway
  endpoint name). Additive; no field was removed or renamed, the pinned fields are unchanged.
  The HTTP schema is now written to `ground_station/backend/openapi.json` (`tests/test_handoff.py`
  keeps it equal to the code and checks every route is listed above).

- **MQTT 1.2.0 live 3D map (GS-LIVE-MAP-001, ADR 2026-12-03 "Canlı 3B Harita Yer İstasyonunda"):** the
  registry gets one inbound topic, `mapping_cloud` (`rover/{rover_id}/mapping/cloud`, qos 0, not retained,
  `interfaces/schemas/mapping_cloud.schema.json`). One new route, `GET /api/map/live?known=<message_id>`:
  the newest map's facts (`in_contract`, `available`, `message_id`, `map_stamp`, `age_s`, `stale`,
  `stale_after_s` = 15, counts, `origin`, `scale_m`) and `points_b64` only when `known` is not the newest
  map. The map (~320 kB) is not in `/api/rover`, not on `/ws` and not in the event log (one
  `live_map_first` event per backend run). Additive; no route, field, WebSocket type or error code was
  removed or renamed.
- **GS-FAILURE-REASONS-001 (2026-12-03):** screen texts only. A failed mission's `error_code` is shown in
  Turkish (`frontend/src/failures.ts`, `backend/src/gs_backend/failures.py`; codes from ADR 2026-12-03
  "Navigasyon Başarısızlık Nedenleri"), and the detection label of `backpack` is "Sırt çantası" (plus
  "(test işaret nesnesi)" in simulation). No route, field, error code or contract changed.
- **GS-MEASURE-3D-001 (2026-12-04):** screen only. "Ölç" on the 3D view measures distance and top-view
  area between clicked map points (`frontend/src/measure.ts`). Nothing is sent or saved; no route, field,
  error code or contract changed.

- **GS-REPORT-EXPORT-001 (2026-12-04):** "Veri & Raporlar" -> "Görev raporu" downloads one mission's report.
  Two new read-only routes, `GET /api/missions/{mission_id}/report.csv` and `GET /api/missions/{mission_id}/report.pdf`
  (`backend/src/gs_backend/report.py`, PDF written by `pdf.py` without a new dependency), and one new error code,
  `MISSION_NOT_FOUND` (404, the id is not in this backend run). The report is built from what the backend already
  has (mission, sent command, last survey status, suspected points, event log). Every report carries mode, UTC
  times, map frame and georeference state, software/contract revision and the statement "Rover kanıtı arazi
  temizleme sertifikası değildir." (GROUND_SURVEY_UI.md). Additive; MQTT 1.2.0 and the schemas are unchanged,
  no route, field, WebSocket type or error code was removed or renamed.

- **GS-MISSION-DB-001 (2026-12-17, TESLIM.md H3):** missions, their report data and the event log are also
  written to one SQLite file (`backend/src/gs_backend/store.py`, default `ground_station/backend/logs/missions.sqlite3`,
  `GS_DB=off` = memory only as before). `GET /api/missions` and the two report routes now also know missions of
  earlier backend runs; `MISSION_NOT_FOUND` now means "not in the mission database". One new configuration key
  in the existing `GS_*` family, `GS_DB`. No route, field, WebSocket type or error code was added, removed or renamed;
  MQTT 1.2.0 and the schemas are unchanged.

- **GS-SMALL-FIXES-001 (2026-12-17, TESLIM.md H2, H4):** two configuration keys in the `GS_*` family.
  `GS_NO_ANSWER_S` (3-120 s, default 10) sets when a command without `mission_status` gets the `no_answer_after_s`
  note (the field and its meaning are unchanged). `GS_HTTP_REMOTE=allowed` (shell only) is now required to listen
  on an address other than this computer. No route, field, WebSocket type or error code changed.

- **GS-SURVEY-HISTORY-001 (2026-12-17):** the mission database keeps an append-only history of route revisions
  and suspected-point changes (`revisions` table, database layout version 2); the mission report gets two more
  sections (route revisions, suspected-point history). No route, field, WebSocket type or error code changed;
  MQTT 1.2.0 and the schemas are unchanged.
- **GS-FAKE-SCENARIOS-002 (2026-12-17):** Fake Rover gets three more survey scenarios (`noisy_duplicate`,
  `degraded_detector`, `localization_loss`). The rover card and the event text show the health codes
  `DETECTOR_DEGRADED`, `LOCALIZATION_LOST` and `LOW_BATTERY` in Turkish (screen text only; the code itself is
  unchanged in the API, the events and the report). No route, field, WebSocket type or error code changed;
  MQTT 1.2.0 and the schemas are unchanged (`fault_codes` was already a free list of strings).

- **GS-AREA-3D-001 (2026-12-17):** screen only. "Alan çiz" on the 3D view adds corners to the same survey
  polygon draft as the 2D map; the survey is still sent only by "Görevi Oluştur ve Başlat" (`POST
  /api/missions/survey`, unchanged). The 3B Harita tab also shows the Görev komutları box. No route, field,
  WebSocket type or error code changed.

- **GS-DOG-LABEL-001 (2026-12-17):** screen only. Detection class `dog` is shown as "Köpek" (new screen kind
  `animal`, own colour). `class_id` is free text in `perception/detections` 1.0.0, so the schema and MQTT
  1.2.0 are unchanged; the AI team adds the class to its model.

- **GS-RTK-PREP-001 (2026-12-22, W12, waits for Rover Core approval):** fields added only. `GET /api/gnss`
  (and the report's georeference line) gains `accuracy_m`, `satellites`, `georeference` and `overlap`
  (RTK position in map metres + gap); every old field keeps its name and meaning. MQTT 1.2.0 -> 1.3.0 is
  additive (optional `gnss` on WGS84 `telemetry_pose`, new retained `navigation_georeference`). WGS84
  commands stay 409. No route, WebSocket type or error code changed.
- **GS-DOG-LABEL-REMOVE-001 (2026-12-24):** screen only. The AI team dropped the `dog` class from its plan
  (`workspaces/ai_perception/HANDOFF.md`, 2026-12-24), so the "Köpek" label is removed. A `dog` id would
  again show as "dog (tanımsız sınıf)". Schema and MQTT unchanged.

## Not frozen (still TBD, outside the Ground Station)

Physical Gateway address, broker auth/TLS deployment, physical `ROVER_ID`, `VIDEO_TRANSPORT`
ADR and the Gazebo camera publisher, colorized 3D map upload (T5, R17.5), roles/permissions. (Database: SQLite
file for the single Ground Station, GS-MISSION-DB-001; a shared/multi-user database would be a new decision.)
Filling these in is configuration (an endpoint file), not a UI contract change.

## Demo and tests kept green

- `ground_station/tools/gs_e2e_check.py` (EXP_GCS_006): end-to-end demo, operator errors, outages, video.
- `ground_station/tools/gcs_latency.py` (EXP_GCS_004/005): parity and latency.
- `ground_station/tools/gateway_check.py` (EXP_GCS_007): Gateway endpoint check and rehearsal.
- `ground_station/tools/gs_screen_record.py` (EXP_GCS_008): screen recording of the disconnect tests.
- `ground_station/tools/answer_time.py` (EXP_GCS_009): command answer time, suggests `GS_NO_ANSWER_S`;
  `ground_station/tools/turan_day.py` runs the Gazebo reruns (007 check, 009, 005, 006 demo + errors) in one go.
- `ground_station/tools/gs_start.py` / `gs_test.py`: start the Ground Station / run every check with one command on
  macOS, Linux and Windows (standard library only; development helpers, no new endpoint).
- Unit/integration tests: `ground_station/backend` (pytest), `ros2_ws/src/rover_mock/standalone`
  (pytest), `ground_station/frontend` (vitest + build).
