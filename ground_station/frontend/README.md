# Ground Station frontend (GS-FRONTEND-001, v0.2)

Zeynep's operator UI. It talks to the FastAPI backend (`ground_station/backend/`) through its agreed HTTP/WebSocket interface, never directly to ROS/DDS, MQTT or the Fake Rover process. Provider mode (`runtime_mode`) is displayed but does not select separate schemas or UI business paths.

Framework: React + TypeScript + Vite. Package manager: npm, with the committed `package-lock.json`.

## v0.2 scope

First screen prototype with the "Saha kontrol" dark theme: top bar (rover id, runtime mode, backend and broker links, clock); 2D local map (`local_map`, frame `map`, metres) with rover, heading, trail, picked target (dashed) and sent target (solid, with route line and remaining distance); navigate / stop / return_home buttons; active mission with progress bar and mission history; telemetry tiles (battery, speed, heading, pose age) with operating state, health and rejected message count.

The browser talks only to the Vite dev server (127.0.0.1:5173). `/api` and `/ws` are forwarded to the backend at 127.0.0.1:8000 (`vite.config.ts`), so the backend needs no CORS setting. Field names are the canonical schema names the backend already validated; no schema copies live here.

Behaviour rules:

- A map click only selects a target. A command is sent only by a button.
- Results come from `/ws` (`command_sent`, then `mission_status`), not from the button response. A failed command shows the backend error code (`BROKER_DISCONNECTED`, `SCHEMA_INVALID`, `WGS84_DISABLED`) and is never retried automatically.
- `local_map` and WGS84 poses are kept separate and never converted into each other.
- The WebSocket reconnects every 2 s after a drop.
- The sent target is drawn only while its mission is active (`isMissionActive`).
- The trail skips points closer than 5 cm to the last one (`TRAIL_MIN_STEP_M`), so a standing rover does not push the old path out of the 300-point limit.

## Run (macOS, from this folder)

Start mosquitto, the Fake Rover and the backend first (see the backend README), then:

    npm ci          # installs the exact versions in package-lock.json
    npm run dev     # http://127.0.0.1:5173
    npm test        # vitest: geometry + roverState (10 tests)
    npm run build   # type check + production build

## Files

| File | Job |
| --- | --- |
| `src/types.ts` | Shapes of backend snapshot, /ws events, missions |
| `src/api.ts` | The only HTTP caller (`/api/...`) |
| `src/roverState.ts` | Pure function: old state + one /ws event -> new state, trail |
| `src/useRover.ts` | One WebSocket, reconnects every 2 s when it drops |
| `src/geometry.ts` | local_map metres <-> SVG pixels (y axis flipped) |
| `src/MapView.tsx` | SVG grid, rover, trail, picked and sent target, route line, scale; click picks a target |
| `src/MissionPanel.tsx` | Picked target, buttons, active mission, history |
| `src/StatusPanel.tsx` | Telemetry tiles, operating state, health, rejected count |
| `src/TopBar.tsx` | Rover id, runtime mode, backend/broker links, clock |
| `src/styles.css` | Dark theme; all colours in `:root` |
| `src/App.tsx` | Joins the pieces |

## Tested browser behaviour (2026-10-29, macOS Safari, Fake Rover, ROVER_ID ika-dev-zeynep)

- Backend stopped -> "Backend bağlantısı: kopuk"; backend restarted -> reconnected without page reload, snapshot filled.
- `rover-mock-send navigate 5 3` -> rover moved on the map with trail and heading.
- Map click + "Hedefe git" -> mission `running`; "Durdur" while moving -> `cancelled` ("Stopped: operator_request"); "Eve dön" -> `completed`.
- Stale retained `mission_status` at backend start was rejected and counted (rejected = 1).

v0.2 "Saha kontrol" theme (2026-11-01, same setup):

- Top bar shows backend and broker green; telemetry tiles update while the rover moves.
- "Hedefe git" -> sent target drawn solid with route line and distance; a new click while moving stays a separate dashed target; the sent target disappears when the mission ends.
- After the rover stops, the trail stays the same length.

## Planned views (later tasks)

Explicitly separate GNSS/WGS84 position and RTK quality (W02); target and local-map survey polygon selection; traversability, survey evidence, suspected-hazard and candidate-route layers (W03); 3D/colourized map (Three.js proposal, W04); detection, video and log views. `scanned_no_indication` must not be shown as safe/cleared. Video and full point clouds do not use MQTT payloads.

## Not done yet

WGS84/RTK view, survey, 3D viewer, authentication, persistent mission log.
