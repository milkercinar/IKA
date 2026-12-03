"""Writes the backend's HTTP schema (OpenAPI) to ground_station/backend/openapi.json (W14).

The file is part of the handoff package: it lists every route, its parameters and
request bodies, so the next developer (or a tool) can read the backend contract
without running it. tests/test_handoff.py fails when the routes change and this
file was not written again:

    uv run --locked python -m gs_backend.schema_export

The WebSocket /ws messages are not in OpenAPI; they are described in
ground_station/TESLIM.md and pinned in tests/test_ui_contract.py.
"""

from __future__ import annotations

import json
from pathlib import Path

from .config import Settings, find_repo_root
from .main import create_app


def schema_path(root: Path) -> Path:
    return root / "ground_station" / "backend" / "openapi.json"


def build_schema(root: Path) -> dict:
    # The app is only built, never started: no broker is needed.
    settings = Settings(repo_root=root, rover_id="ika-dev-schema", mqtt_host="127.0.0.1", mqtt_port=1883)
    return create_app(settings=settings).openapi()


def schema_text(root: Path) -> str:
    return json.dumps(build_schema(root), ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def main() -> None:
    root = find_repo_root()
    path = schema_path(root)
    path.write_text(schema_text(root), encoding="utf-8")
    paths = json.loads(path.read_text(encoding="utf-8"))["paths"]
    print(f"{path.relative_to(root)}: {len(paths)} routes")


if __name__ == "__main__":
    main()
