"""W14 handoff package: the written backend schema stays in step with the code."""

import json

from gs_backend.schema_export import schema_path, schema_text


def test_openapi_file_is_up_to_date(repo_root):
    written = schema_path(repo_root).read_text(encoding="utf-8")
    assert written == schema_text(repo_root), (
        "ground_station/backend/openapi.json is old: run "
        "`uv run --locked python -m gs_backend.schema_export` and commit it"
    )


def test_openapi_lists_the_frozen_routes(repo_root):
    paths = json.loads(schema_path(repo_root).read_text(encoding="utf-8"))["paths"]
    routes = {f"{method.upper()} {path}" for path, item in paths.items() for method in item}
    freeze = (repo_root / "ground_station" / "UI_CONTRACT_FREEZE.md").read_text(encoding="utf-8")
    for route in routes:
        assert f"`{route}`" in freeze, f"{route} is in the code but not in UI_CONTRACT_FREEZE.md"


def test_handoff_documents_exist(repo_root):
    gs = repo_root / "ground_station"
    for name in ("TESLIM.md", "KULLANIM_KILAVUZU.md", "DEMO_PAKETI.md"):
        text = (gs / name).read_text(encoding="utf-8")
        assert len(text) > 500, name
    # The guide must never call scanned ground safe (DECISIONS.md, mine-aware survey).
    guide = (gs / "KULLANIM_KILAVUZU.md").read_text(encoding="utf-8").lower()
    for word in ("güvenli bölge", "mayınsız", "temizlendi"):
        assert word not in guide
