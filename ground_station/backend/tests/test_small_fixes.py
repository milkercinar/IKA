"""TESLIM.md H2 and H4 (GS-SMALL-FIXES-001).

H2: the "no answer" wait is GS_NO_ANSWER_S (default 10 s), so a slower Gazebo rover
    does not raise a false alarm.
H4: there is no login yet, so the backend refuses to listen beyond this computer
    unless GS_HTTP_REMOTE=allowed is given in the shell.
"""

from __future__ import annotations

from dataclasses import replace

import pytest

from gs_backend.config import ConfigError, load_settings
from gs_backend.main import NO_ANSWER_AFTER_S


@pytest.fixture
def env(monkeypatch, repo_root):
    for key in ("GS_NO_ANSWER_S", "GS_HTTP_HOST", "GS_HTTP_REMOTE", "GS_GATEWAY"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("ROVER_ID", "ika-dev-test")
    return lambda: load_settings(repo_root)


def test_no_answer_default_is_unchanged(env):
    assert env().no_answer_after_s == NO_ANSWER_AFTER_S == 10.0


@pytest.mark.parametrize("text, value", [("25", 25.0), ("7,5", 7.5), ("120", 120.0)])
def test_no_answer_can_be_set(env, monkeypatch, text, value):
    monkeypatch.setenv("GS_NO_ANSWER_S", text)
    assert env().no_answer_after_s == value


@pytest.mark.parametrize("text, words", [("abc", "sayı değil"), ("1", "3-120"), ("500", "3-120")])
def test_bad_no_answer_is_refused_in_turkish(env, monkeypatch, text, words):
    monkeypatch.setenv("GS_NO_ANSWER_S", text)
    with pytest.raises(ConfigError, match=words):
        env()


def test_backend_uses_the_setting(settings, contract):
    from fastapi.testclient import TestClient

    from test_api import RecordingTransport
    from test_user_errors import Clock

    from gs_backend.main import create_app
    from gs_backend.state import RoverState

    clock = Clock()
    t = RecordingTransport(replace(settings, no_answer_after_s=30.0), contract, RoverState(contract, clock=clock))
    app = create_app(transport=t)
    with TestClient(app) as client:
        client.post("/api/missions/navigate",
                    json={"coordinate_system": "local_map", "target": {"x_m": 1, "y_m": 1, "yaw_rad": 0}})
        clock.t += 20
        assert t.state.flag_unanswered(30.0) == []  # 20 s < 30 s: no false alarm
        clock.t += 11
        found = t.state.flag_unanswered(30.0)
    assert len(found) == 1 and found[0]["no_answer_after_s"] == 30


@pytest.mark.parametrize("host", ["127.0.0.1", "localhost", "::1", "127.0.1.1"])
def test_this_computer_is_always_allowed(env, monkeypatch, host):
    monkeypatch.setenv("GS_HTTP_HOST", host)
    assert env().http_host == host


@pytest.mark.parametrize("host", ["0.0.0.0", "192.168.1.20", "100.116.115.40"])
def test_network_listen_needs_explicit_allow(env, monkeypatch, host):
    monkeypatch.setenv("GS_HTTP_HOST", host)
    with pytest.raises(ConfigError, match="GS_HTTP_REMOTE=allowed"):
        env()
    monkeypatch.setenv("GS_HTTP_REMOTE", "allowed")
    assert env().http_host == host


def test_allow_in_env_file_is_ignored(repo_root, tmp_path, monkeypatch):
    for key in ("GS_HTTP_HOST", "GS_HTTP_REMOTE", "GS_GATEWAY", "GS_NO_ANSWER_S"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("ROVER_ID", "ika-dev-test")
    root = tmp_path / "repo"
    (root / "compatibility").mkdir(parents=True)
    (root / "compatibility" / "mqtt_contract.yaml").write_text("x: 1\n")
    (root / ".env").write_text("ROVER_ID=ika-dev-test\nGS_HTTP_HOST=0.0.0.0\nGS_HTTP_REMOTE=allowed\n")
    with pytest.raises(ConfigError, match="GS_HTTP_REMOTE"):
        load_settings(root)
