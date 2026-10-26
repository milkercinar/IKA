# Repository and Git Plan

Use a monorepo while interfaces and integration are evolving. Canonical product areas are `ros2_ws/`, `ground_station/`, `ai/`, `interfaces/`, `compatibility/`, `docker/`, `docs/` and `workspaces/`. The Ground Station product-code home is `ground_station/backend/` for FastAPI/domain/MQTT/WebSocket and `ground_station/frontend/` for the React/equivalent UI. Its separate Fake Rover provider lives in `ros2_ws/src/rover_mock/standalone/`; `workspaces/ground_station/` is task memory, not application code. See [product layout](../../ground_station/README.md).

Each runnable Python app owns a `pyproject.toml` and committed `uv.lock` in its own directory. Fake Rover's lock is already at `ros2_ws/src/rover_mock/standalone/uv.lock`; the backend receives its own lock when implemented. `.venv`, `.env` and credentials are never committed. Frontend package manager and corresponding lockfile are frozen by the frontend implementation task.

## Branches

- `main`: reviewed stable integration.
- `develop`: integration candidate.
- `feature/autonomy-*`
- `feature/ai-*`
- `feature/ground-station-*`
- `feature/simulation-*`
- `feature/mechanical-*`
- `feature/electrical-*`

No new direct feature development on `main`. The repository's historical baseline commits already exist on `main`; they are preserved rather than rewritten. Create/adopt `develop` as the integration branch when the team starts concurrent feature work, and merge reviewed/tested slices into `main`. Contract changes require ADR, cross-team review and synchronized docs/config/examples/tests. Binary datasets, bags, CAD binaries/meshes and weights follow a separate reviewed storage policy and are not committed casually.

## Integration Rhythm

Every 1–2 weeks merge a tested slice and run the canonical target-select -> navigate -> map -> detect -> report scenario. A change is not complete until relevant workspace records and experiment/test evidence are updated.
