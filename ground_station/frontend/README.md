# Ground Station frontend (GS-FRONTEND-001, v0.9 voice/typed request drafts: GS-VOICE-DRAFTS-001)

Zeynep's operator UI. It talks to the FastAPI backend (`ground_station/backend/`) through its agreed HTTP/WebSocket interface, never directly to ROS/DDS, MQTT or the Fake Rover process. Provider mode (`runtime_mode`) is displayed but does not select separate schemas or UI business paths.

Framework: React + TypeScript + Vite. Package manager: npm, with the committed `package-lock.json`.

## v0.2 scope

First screen prototype with the "Saha kontrol" dark theme: top bar (rover id, runtime mode, backend and broker links, clock); 2D local map (`local_map`, frame `map`, metres) with rover, heading, trail, picked target (dashed) and sent target (solid, with route line and remaining distance); navigate / stop / return_home buttons; active mission with progress bar and mission history; telemetry tiles (battery, speed, heading, pose age) with operating state, health and rejected message count.

The browser talks only to the Vite dev server (127.0.0.1:5173). `/api` and `/ws` are forwarded to the backend at 127.0.0.1:8000 (`vite.config.ts`), so the backend needs no CORS setting. Field names are the canonical schema names the backend already validated; no schema copies live here.

Behaviour rules:

- A map click only selects a target. A command is sent only by a button.
- Results come from `/ws` (`command_sent`, then `mission_status`), not from the button response. A failed command shows the backend error code (`BROKER_DISCONNECTED`, `SCHEMA_INVALID`, `POLYGON_INVALID`, `GNSS_FIX_LOW`, `WGS84_DISABLED`) and is never retried automatically.
- W09: a mission-starting button (Hedefe Git, Görevi Oluştur ve Başlat, Eve Dön, Görevi Başlat, Noktaya Git) sends once per press; while the request is on its way the buttons say "Gönderiliyor…" and a second press does nothing. Durdur is never locked.
- W09: a mission the rover never answered (backend `no_answer_after_s`) shows the amber badge "yanıt yok" and "Rover 10 sn'dir yanıt vermedi" in Görev durumu; it stays active so Durdur still works.
- `local_map` and WGS84 poses are kept separate and never converted into each other.
- The WebSocket reconnects every 2 s after a drop.
- The sent target is drawn only while its mission is active (`isMissionActive`).
- The trail skips points closer than 5 cm to the last one (`TRAIL_MIN_STEP_M`), so a standing rover does not push the old path out of the 300-point limit.

## v0.3 scope: area survey and position source (GS-SURVEY-UI-001)

- Map mode tabs: "Hedef" (click picks a navigate target) and "Alan tarama" (each click adds a polygon corner). "Taramayı başlat" sends the polygon to `POST /api/missions/survey`, which publishes `command/survey_area`. Before sending, the screen blocks fewer than 3 corners, crossing edges and areas under 1 m²; the rover still checks the polygon itself (`INVALID_SURVEY_POLYGON`, `SURVEY_AREA_OUT_OF_FAKE_LIMITS`).
- Survey layers (`src/survey.ts`), drawn only for the mission in the latest `mission/survey_status`: sent area boundary; passed-over strip (poses whose `mission_id` is the sent survey, drawn 2 m wide: an estimate, the contract has no scanned-area geometry); planned route (`navigation/survey_route`, newest `route_revision`); suspicious points (`perception/ground_anomalies`) with their `position_uncertainty_m` circle.
- Uncertain state: a point is drawn as "belirsiz" (dashed amber, "?") until it has at least 3 observations and confidence >= 0.7 (`SURE_MIN_OBSERVATIONS`, `SURE_MIN_CONFIDENCE`). These thresholds only change the drawing; they are not a safety decision. Stale survey data dims the layers and shows "eski veri".
- Survey panel: phase, state, progress, one stacked bar of `areas_m2` (scanned with no indication, degraded, not scanned, unreachable) and counts of suspected / uncertain points. Wording never says safe or cleared.
- Position source row (`src/gnss.ts`, low-GNSS-fix guard, W06): `local_map` received or not, and "RTK: bilinmiyor" because `telemetry_pose` 1.0.0 has no fix-quality field. WGS84 numbers are shown only with RTK fixed; otherwise a received WGS84 pose shows as "WGS84 gizlendi" with an amber warning, and the backend refuses WGS84 targets (`GNSS_FIX_LOW`). When the contract gets a fix field, only `fixQuality()` in `gnss.ts` and `fix_quality()` in backend `gnss.py` change.
- Hardware delivery panel (`src/HardwarePanel.tsx`, W06): Ölçüldü / Geldi, ölçülmedi / Gelecek / Gelmedi groups from `GET /api/hardware` (read-only `config/hardware/bom.yaml`), model or TBD, and where that hardware's data shows on screen today. A note says screen data is simulated while `runtime_mode` is not `real`.

## v0.4 scope: AI detections and 3D colored cloud (GS-PERCEPTION-VIEW-001, W07)

- Detection panel (`src/detections.ts`, `src/DetectionPanel.tsx`) shows `perception/detections` 1.0.0: a small 16:9 camera frame with the boxes (`bbox_px`) and one row per object with confidence. Classes: `person` İnsan, `car` Araba, `truck` Kamyon, `backpack` **Sırt çantası** (marker kind, own teal colour; never shown as mine or hazard). In a simulated run (Fake / Gazebo) it reads "Sırt çantası (test işaret nesnesi)", because there the bag is our harmless test object; with a physical rover only "Sırt çantası", so a real bag in the field is not taken for the test object (İlker, 2026-12-03). `dog` **Köpek** (own `animal` kind, pink; GS-DOG-LABEL-001, ready before the model has the class). Unknown classes are shown by their id with "tanımsız sınıf".
- An empty `detections` list shows "Şu an tespit yok"; no message for 3 s shows "Tespit yayını yok" and hides old boxes.
- One-frame false alarms: an object is "doğrulandı" only when its class is in at least 2 of the last 3 messages (`CONFIRM_MIN`, `CONFIRM_FRAMES`); otherwise it is drawn faded and dashed as "doğrulanıyor". Display rule only, not a safety decision. The sample's single `truck` stays unconfirmed.
- "simulated" badge on detections and on the 3D view unless `telemetry_status.runtime_mode` is `real`. Model and dataset versions are shown under the panel.
- 3D view (`src/CloudView.tsx`, Three.js + `PLYLoader` + `OrbitControls`), opened with the "3B bulut" tab next to "2B harita". Loads `colorized_scan.ply` (one scan) or `colorized_map.ply` (117 scans merged) from `GET /api/cloud/{name}`. Frame `map`, REP-103: the camera's up is +z and the grid lies on x-y, axes x red / y green / z blue. The rover marker uses the same `local_map` pose as the 2D map. Three.js is loaded only when the tab is first opened (`React.lazy`).
- Live 3D transport is TBD; the view shows the AI sample files and says so.
- Replay without Gazebo: `rover-mock-detections --loop` in `ros2_ws/src/rover_mock/standalone` publishes `ai/samples/ground_station_v0.1/detections.jsonl` with this rover's id.

## v0.5 scope: event log, reconnect, 2D/3D sync (GS-EVENTS-RECONNECT-001, W05)

- Event log panel under the map (`src/events.ts`, `src/EventPanel.tsx`): timed list, newest on top, coloured dot per level (info / warn / error), filters Tümü / Bağlantı / Komut / Görev / Veri, "İndir" saves the list as CSV. Backend events come with every `/ws` snapshot and live as `{"type": "event"}`; the screen adds its own link lines ("Ekran ile backend arasındaki bağlantı koptu", "yeniden bağlandı (N sn kesinti)") because the backend cannot report its own absence. Both are merged by time.
- Reconnect: the WebSocket still retries every 2 s; after it is back, the new snapshot brings the backend's whole recent event list. While the backend is unreachable the top bar shows the broker as grey "Broker ?" (unknown), not the last green value.
- Command errors are shown in operator words, e.g. `BROKER_DISCONNECTED` -> "broker bağlı değil. Komut bekletilmez; bağlantı gelince yeniden basın."
- 2D/3D sync (`src/scene3d.ts`): the 3D view draws the same layers as the 2D map from the same data: survey area, polygon being drawn, passed path, planned route (dashed), trail, suspicious points (uncertainty circle; sure = red, uncertain = dashed amber), sent target (ring + 1.5 m pole) and picked target (dashed). Same colours as the 2D legend; layers float a few cm above z = 0. "Rover" button looks at the rover. Areas are still drawn on the 2D map. The AI sample cloud is from another sim scene, so it may not line up with Fake Rover layers.

## v0.6 scope: detector hazard overlay (GS-HAZARD-OVERLAY-001, W07)

- Suspected-point memory (`src/hazards.ts`): every point the rover reported in the current survey mission is kept. A point missing from a newer `perception/ground_anomalies` list is not deleted: it is drawn grey and dashed as "rover listeden çıkardı" (GROUND_SURVEY_UI.md: never silently delete a hazard event). Value changes count as revisions; a new survey mission starts a new list. The backend writes the same changes to the event log (`hazard_new`, `hazard_revised` for a confidence change of at least 0.10, `hazard_dropped`, `hazard_back`), so the audit trail survives a page reload.
- Camera directions (`cameraOverlay()` in `src/detections.ts`): the camera's field of view as a faint triangle and one dashed ray per detected object, in the class colour (unconfirmed = faded). `perception/detections` has no distance, so a ray is a direction only ("mesafe ?"), never a position. Camera numbers from the sim config: 90° HFOV, 0.64 m in front of base_link, looking forward.
- Layer switches (`src/LayerToggles.tsx`): Tarama / Şüpheli noktalar / Kamera yönleri, for 2D and 3D together. Hidden, never deleted.
- Point list in the survey panel: level, confidence, observations, ±m, last seen, revisions. A click highlights the point (white ring in 2D, ring + pole in 3D).

## v0.7 scope: live front-camera video (GS-LIVE-CAMERA-001, W08)

- Path of a frame: camera -> RTSP -> MediaMTX -> WebRTC -> browser. The backend only says where the video is (`GET /api/video`); the video never passes through the backend and never through MQTT. MediaMTX settings: `ground_station/video/` (README there).
- `src/video.ts` (pure, tested with a stand-in RTCPeerConnection): WHEP player. Receive-only offer, `POST` with `Content-Type: application/sdp`, 201 + answer. Any failure (MediaMTX not running, no camera yet = 404, connection lost) closes the connection, drops the picture (no frozen frame shown as live), tells MediaMTX goodbye (`DELETE` the session) and tries again every 2 s.
- `src/useVideo.ts`: asks `/api/video` when the backend link comes up, keeps one connection while the page is open, measures fps and picture size once a second.
- The detection panel is now "Ön kamera ve tespitler": the live video sits behind the detection boxes in the same 16:9 frame. A line under it says `Video canlı · 1280×720 · 15 fps · WebRTC`, "Bağlanıyor…", "Kamera yayını yok, 2 sn'de bir yeniden deneniyor" or why video is off (`VIDEO_TRANSPORT=TBD`, RTSP not playable in a browser, bad `GS_VIDEO_URL`). The boxes come from the newest detections message, not from the video frame itself, so they can lag the picture a little; the panel says so. "Büyüt" makes the panel large over the page (same connection).
- Fake camera without Gazebo: `rover-mock-camera` in `ros2_ws/src/rover_mock/standalone` (ffmpeg test picture, clearly not a real camera).

## v0.8 scope: TURAN Ground layout (GS-TURAN-GROUND-LAYOUT-001, W10)

- The screen follows the TURAN Ground reference design (`docs/07_ground_station/TURAN_GROUND_REQUIREMENTS.md`): top bar with six tabs (Operasyon, Görev Planlama, 3B Harita, Modüller, Veri & Raporlar, Ayarlar), connection pill, clock and date. The last open tab is remembered per browser (`localStorage`, optional).
- **Operasyon** is one screen without page scroll on a laptop (>= 1280 px wide; narrower windows stack and scroll): rover card, module card, quick commands (left); front camera with camera list, map with tool column and zoom, mission commands (centre); compact 3D map with an info box (bottom); mission status, map layers, alerts and events (right).
- **Görev Planlama**: big map + mission commands, mission status, survey panel, mission list. **3B Harita**: big 3D view + layers, status, survey panel. **Modüller**: what the module page will show (all TBD) + hardware delivery list. **Veri & Raporlar**: mission report (pick a mission, download PDF / CSV: `ReportPanel.tsx`, `reports.ts`; the backend writes the files) + full event log + mission list + rosbag records. **Ayarlar**: read-only connection, video and 3D settings.
- Only contract data is shown. Boxes of the design without a contract field say "yok"/"TBD" with the reason as a tooltip (`src/operation.ts` `MISSING`): RTK quality, temperatures, pause, manual control, route follow, lane spacing / speed limit, ETA, panorama and side/rear cameras, modules, satellite/terrain base map, no-go layer, 3D export. The reference image's numbers (48 V, RTK FIX, cm accuracy) are not shown.
- The red strip under the quick commands is a note, not a button: the physical E-stop is on the rover; the on-screen "Durdur" is a software `command/stop`.
- Map zoom: `+`/`−` step through ±5, 10, 15, 25, 40 m (grid every 5 m when far).
- All state stays in `App.tsx`, so switching tabs never loses a drawn polygon, picked target or layer choice.

## Run (macOS, from this folder)

Start mosquitto, the Fake Rover and the backend first (see the backend README), then:

    npm ci          # installs the exact versions in package-lock.json
    npm run dev     # http://127.0.0.1:5173
    npm test        # vitest: geometry, roverState, survey, gnss, detections (29 tests)
    npm run build   # type check + production build

## Files

| File | Job |
| --- | --- |
| `src/types.ts` | Shapes of backend snapshot, /ws events, missions |
| `src/api.ts` | The only HTTP caller (`/api/...`) |
| `src/roverState.ts` | Pure function: old state + one /ws event -> new state, trail |
| `src/useRover.ts` | One WebSocket, reconnects every 2 s when it drops; writes the screen's own link events |
| `src/geometry.ts` | local_map metres <-> SVG pixels (y axis flipped) |
| `src/MapView.tsx` | SVG grid, rover, trail, targets, survey layers, polygon being drawn, scale; click picks a target or adds a corner |
| `src/MissionCommands.tsx` | Command tabs (Bölge Taraması, Noktasal Git, Rota Takip Et = TBD, Eve Dön), drawn area or picked target, TBD fields, send buttons, error text |
| `src/MissionList.tsx` | Active mission and history; a failed mission says why in Turkish (code and English detail on hover) |
| `src/failures.ts` | Pure: mission failure codes (`error_code`) -> Turkish label, "Stopped X.X m from the goal" distance; an unknown code is shown as it is |
| `src/MissionStatus.tsx` | Progress, requested / scanned / left / unreachable area, ETA = yok; when the newest mission failed and nothing runs, the Turkish reason, distance and an "Ayrıntı" with the code |
| `src/QuickCommands.tsx` | Quick command grid (pause and manual greyed out), E-stop note, module card |
| `src/RoverCard.tsx` | Rover card: state, speed (km/h), battery (+ V if sent), RTK = unknown, local pose, heading, temperatures = yok, link, health |
| `src/InfoPages.tsx` | Modüller and Ayarlar pages (read-only) |
| `src/gateway.ts` | W10: Gateway endpoint label, address text and physical motion lock text (`GET /api/gateway`) |
| `src/operation.ts` | Pure: tabs, "why missing" texts, state words, km/h, battery text, mission area summary, clock |
| `src/survey.ts` | Pure: polygon checks, survey layers of the current mission, uncertain vs suspected |
| `src/SurveyPanel.tsx` | Survey phase, progress, area bar, suspected / uncertain counts |
| `src/liveMap.ts` | Pure: live 3D map (MQTT 1.2.0 `mapping_cloud`): unpack `points_b64` (uint16 LE x y z cm + origin), height colours, live/stale/waiting state, Turkish texts |
| `src/useLiveMap.ts` | Polls `GET /api/map/live` every 2 s while a 3D panel is open; downloads the points only when the map changed |
| `src/gnss.ts` | Pure: low-GNSS-fix guard, position source and RTK fix text (fix is unknown in contract 1.1.0) |
| `src/hardware.ts` | Pure: hardware delivery groups in fixed order, badge colours |
| `src/HardwarePanel.tsx` | Hardware delivery status panel (read-only, from bom.yaml) |
| `src/TopBar.tsx` | Brand, six tabs, backend/broker pill, clock and date |
| `src/styles.css` | Dark theme; all colours in `:root` |
| `src/detections.ts` | Pure: class labels (backpack = Sırt çantası, "(test işaret nesnesi)" only in simulation; dog = Köpek), 2-of-3 confirmation, empty / stale states, camera directions on the map |
| `src/DetectionPanel.tsx` | Camera frame with boxes, object list, simulated badge, model version |
| `src/CloudView.tsx` | Three.js 3D view of the colored .ply cloud, z up, rover marker, 2D layers |
| `src/events.ts` | Pure: add / merge / filter event log lines, screen-side link events, CSV |
| `src/EventPanel.tsx` | Event log panel with filters and CSV download |
| `src/scene3d.ts` | Pure: 2D map layers -> 3D line lists (same colours, small z lift) |
| `src/hazards.ts` | Pure: memory of every suspected point of the current survey (dropped ones too), list order |
| `src/LayerToggles.tsx` | "Harita katmanları" list: trail, planned route, scanned strip, mission area, suspected points, camera directions (+ no-go = TBD) |
| `src/App.tsx` | Joins the pieces; six tabs; shared state for map, commands and layers |

## Tested browser behaviour (2026-10-29, macOS Safari, Fake Rover, ROVER_ID ika-dev-zeynep)

- Backend stopped -> "Backend bağlantısı: kopuk"; backend restarted -> reconnected without page reload, snapshot filled.
- `rover-mock-send navigate 5 3` -> rover moved on the map with trail and heading.
- Map click + "Hedefe git" -> mission `running`; "Durdur" while moving -> `cancelled` ("Stopped: operator_request"); "Eve dön" -> `completed`.
- Stale retained `mission_status` at backend start was rejected and counted (rejected = 1).

v0.2 "Saha kontrol" theme (2026-11-01, same setup):

- Top bar shows backend and broker green; telemetry tiles update while the rover moves.
- "Hedefe git" -> sent target drawn solid with route line and distance; a new click while moving stays a separate dashed target; the sent target disappears when the mission ends.
- After the rover stops, the trail stays the same length.

v0.3 survey UI (2026-11-01, cloud Linux Chromium, mosquitto + Fake Rover `--scenario repeated_anomaly --seed 42 --time-scale 8` + backend):

- Drew a 4-corner 12 x 10 m area, "Taramayı başlat" -> `survey_area` running; route, passed-over strip and one suspected point appeared; route revision 2 after the detour.
- Finished `completed` with `ALL_REACHABLE_CELLS_VISITED`: 112 m² scanned with no indication, 8 m² unreachable, 1 suspected point.

v0.5 event log and reconnect (2026-11-25, cloud Linux Chromium, mosquitto + Fake Rover + backend):

- Survey sent -> log shows command, mission accepted -> running, survey phases; 3D view shows the same area, route and trail.
- mosquitto stopped -> "Broker bağlantısı koptu", "Broker'a ulaşılamıyor", after 10 s "Rover'dan 10 sn'dir veri gelmiyor"; "Hedefe git" -> refused, logged as error, not queued. mosquitto started -> "geri geldi (15 sn kesinti), 8 konuya yeniden abone olundu", rover data back.
- Backend stopped -> red Backend, grey "Broker ?", "Ekran ile backend arasındaki bağlantı koptu"; backend started -> "yeniden bağlandı (6 sn kesinti)", earlier events read back from `logs/events.jsonl`.

## v1.1: 3D map measuring tool (GS-MEASURE-3D-001, 2026-12-04)

- "Ölç" button on the 3D view (Operasyon and 3B Harita). While it is on, a left click that does not move (a drag still turns the view) adds a point: a ray from the camera through the mouse, snapped to the nearest map point near the ray (nearest to the camera wins), else where it meets the z = 0 ground (grey dot, the box says so).
- "Mesafe": total 3D length, last piece, flat (top view) length, height difference first -> last. "Alan": top-view area (shoelace on x-y) and perimeter, at least 3 corners; warns when edges cross. "Geri al" / "Temizle" / "Kapat".
- `src/measure.ts` (pure, tested in `measure.test.ts`): `dist3`, `pathLength`, `polygonArea`, `selfIntersects`, `pickPoint`, `rayGround`, Turkish number text. `src/CloudView.tsx` draws dots, line and a light fill on top of the cloud.
- Screen only: nothing is sent, saved or added to the backend; the UI contract is unchanged. Points stay when the live map refreshes (same `map` frame).

## v1.2: draw the survey area in the 3D view (GS-AREA-3D-001, 2026-12-17)

- "Alan çiz" button on the 3D view (Operasyon and 3B Harita), next to "Ölç"; only one of the two is on at a time. A left click that does not move adds a corner, picked like a measuring point (`pickAt`), then `survey.ts cornerFrom3D`: height dropped, rounded to 0.1 m like a 2D map click.
- The corners are App's `draft`, the same one a 2D map click adds to: adding a corner switches the command tab to "Bölge Taraması". The line is the existing `draft` overlay layer; CloudView adds orange corner dots. The box shows corner count, area and `drawHint` (`polygonProblem` text or "Alan hazır").
- Nothing is sent by drawing: the mission starts only from "Görevi Oluştur ve Başlat" (Görev komutları; now also on the 3B Harita tab's side column). UI contract unchanged.

## Planned views (later tasks)

Explicitly separate GNSS/WGS84 position and RTK quality (W02); target and local-map survey polygon selection; traversability, survey evidence, suspected-hazard and candidate-route layers (W03); 3D/colourized map (Three.js proposal, W04); detection and log views (video: v0.7). `scanned_no_indication` must not be shown as safe/cleared. Video and full point clouds do not use MQTT payloads.

## v0.9 scope: voice/typed requests as drafts (GS-VOICE-DRAFTS-001, W08)

- New "Sesli İstek" tab in the mission commands (`VoiceRequest.tsx`, helpers + tests in `voice.ts`). The microphone button uses the browser's Web Speech API (`tr-TR`; Safari and Chrome; greyed out where missing). The browser turns speech into text (Safari/Chrome may use Apple/Google servers for that); the backend gets text only. Typing works the same way.
- The backend returns a draft (see backend README). The card shows its status (Onaya hazır / Eksik bilgi / Gönderilemez), the action, a Turkish summary, what was heard/typed, problems, warnings and a 2-minute countdown. The draft's target or rectangle is previewed on the 2D map and in 3D while the tab is open; map clicks are ignored there.
- "Onayla ve gönder" sends the draft once (`/api/drafts/{id}/approve`); "Reddet" discards it. Driving commands and safety bypass are refused with the reason. Every step is in the event log (`draft_created`, `draft_approved`, `draft_rejected`).

## Not done yet

Real RTK fix quality (needs a contract field), WGS84 map, scanned-area geometry from the rover, live 3D cloud transport, drawing areas in the 3D view, authentication.

## v0.9: Gateway endpoint (GS-GATEWAY-ENDPOINT-001, W10)

- The top bar shows which Gateway the backend uses (Fake Rover / Gazebo / Fiziksel); amber "hareket kilitli" while the physical motion lock is on. Hover shows host:port, TLS, file.
- Ayarlar has a Gateway column: name, file, broker address (TLS, şifreli; never the password), physical motion lock and a warning when the rover's `runtime_mode` does not fit the endpoint name.
- `PHYSICAL_MOTION_BLOCKED` is explained in operator words; Stop is never blocked. Nothing else changed: same routes, same WebSocket messages.
