# Backend implementation home

Zeynep's FastAPI code goes here when its own task is opened. Keep HTTP routes, domain models, the one `RoverTransport` MQTT adapter, payload validation, mission/history storage and WebSocket broadcast here. No ROS imports or provider-specific copies of business logic.

The first backend task must define and test its application entry point, configuration, HTTP/WebSocket routes, broker integration, stale/duplicate handling and local-map/WGS84 separation. Route names are not frozen by this folder skeleton. Read `../README.md` and the canonical Ground Station API/Interface v1 before adding code.

When this becomes a runnable Python app, add its own `pyproject.toml` and commit its own `uv.lock` beside it; keep `.venv/` and `.env` untracked. Fake Rover's lockfile is not the backend's dependency manifest.
