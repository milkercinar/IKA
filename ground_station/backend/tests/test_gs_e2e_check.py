"""ground_station/tools/gs_e2e_check.py: the bookkeeping parts, without a running stack.

The phases themselves need broker + rover + backend (+ MediaMTX); they are run by the
GS-E2E-DEMO-001 B script and recorded in EXP_GCS_006. Here: the result file, the
report, the wait helper and error-code reading.
"""

from __future__ import annotations

import importlib.util
import json

from gs_backend.config import find_repo_root

TOOL = find_repo_root() / "ground_station" / "tools" / "gs_e2e_check.py"
spec = importlib.util.spec_from_file_location("gs_e2e_check", TOOL)
e2e = importlib.util.module_from_spec(spec)
spec.loader.exec_module(e2e)


def test_results_and_report(tmp_path, capsys):
    out = tmp_path / "r.jsonl"
    run = e2e.Run("errors", out)
    run.check("E1", "Kesişen alan reddedildi", True, "HTTP 422 | POLYGON_INVALID")
    assert run.passed()
    md = tmp_path / "r.md"
    assert e2e.report(out, md) == 0
    table = md.read_text()
    assert "| Kullanıcı hataları | E1 | Kesişen alan reddedildi | GEÇTİ | HTTP 422 / POLYGON_INVALID |" in table
    assert "Toplam: 1/1 geçti" in table

    e2e.Run("demo", out).check("D1", "Backend açık", False, "broker yok")
    assert e2e.report(out, None) == 1
    assert [json.loads(line)["ok"] for line in out.read_text().splitlines()] == [True, False]


def test_empty_report_fails(tmp_path):
    out = tmp_path / "r.jsonl"
    out.write_text("")
    assert e2e.report(out, None) == 1


def test_wait_for_returns_value_and_time():
    calls = iter([None, None, {"ok": 1}])
    value, took = e2e.wait_for(lambda: next(calls), timeout=2, every=0.01)
    assert value == {"ok": 1} and took < 1
    value, took = e2e.wait_for(lambda: None, timeout=0.05, every=0.01)
    assert value is None and took == 0.05


def test_error_code_reads_backend_errors():
    api = e2e.Api("http://x")
    assert api.error_code({"detail": {"error": "POLYGON_INVALID", "reason": "x"}}) == "POLYGON_INVALID"
    assert api.error_code({"detail": [{"msg": "pydantic"}]}) == "REQUEST_INVALID"
    assert api.error_code(None) is None


def test_whep_answers_none_when_nobody_listens():
    assert e2e.whep_answers("http://127.0.0.1:9/front/whep") is None
