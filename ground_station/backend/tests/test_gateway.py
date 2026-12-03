"""W10 Gateway endpoints (GS-GATEWAY-ENDPOINT-001): config files, /api/gateway, physical motion lock, TLS.

What must hold:
- GS_GATEWAY=<name> reads ground_station/gateways/<name>.env; shell variables > that file > .env.
- An endpoint file must name its own broker; an empty MQTT_HOST stops the start (never guessed).
- Only address keys are allowed in an endpoint file; GS_PHYSICAL_MOTION only from the shell.
- Motion commands to a physical rover are refused with 409 PHYSICAL_MOTION_BLOCKED (also an
  approved draft); Stop always goes out. The rover reporting runtime_mode "real" locks too.
- /api/gateway never shows the password.
- The backend really logs in to a TLS + password broker (real mosquitto, skipped if missing).
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import time
from dataclasses import replace
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from conftest import message, raw, status_data
from test_api import RecordingTransport

from gs_backend.config import ConfigError, Settings, load_settings
from gs_backend.events import EventLog
from gs_backend.gateway import endpoint_kind, motion_block
from gs_backend.main import create_app
from gs_backend.state import RoverState
from gs_backend.transport import RoverTransport

TOOLS = Path(__file__).resolve().parents[2] / "tools"
NAV = {"coordinate_system": "local_map", "target": {"x_m": 1, "y_m": 2, "yaw_rad": 0}}


@pytest.fixture
def fake_root(tmp_path, monkeypatch):
    """A tiny repository root: .env + ground_station/gateways/; no real environment leaks in."""
    for key in list(__import__("os").environ):
        if key.startswith(("ROVER_", "MQTT_", "GS_", "VIDEO_")):
            monkeypatch.delenv(key)
    (tmp_path / ".env").write_text("ROVER_ID=ika-dev-zeynep\nMQTT_HOST=localhost\nMQTT_PORT=1883\nVIDEO_TRANSPORT=TBD\n")
    (tmp_path / "ground_station/gateways").mkdir(parents=True)
    return tmp_path


def write_gateway(root: Path, name: str, text: str) -> None:
    (root / "ground_station/gateways" / f"{name}.env").write_text(text)


# ---------------------------------------------------------------- config

def test_without_gateway_env_is_used_as_before(fake_root):
    s = load_settings(fake_root)
    assert (s.gateway, s.mqtt_host, s.mqtt_port, s.mqtt_tls) == ("", "localhost", 1883, False)


def test_gateway_file_overrides_env(fake_root, monkeypatch):
    write_gateway(fake_root, "gazebo", "MQTT_HOST=100.64.0.9\nMQTT_PORT=1884\n")
    monkeypatch.setenv("GS_GATEWAY", "gazebo")
    s = load_settings(fake_root)
    assert (s.gateway, s.mqtt_host, s.mqtt_port, s.rover_id) == ("gazebo", "100.64.0.9", 1884, "ika-dev-zeynep")
    # .env's broker/video values never leak into an endpoint (only ROVER_ID etc. stay)
    with (fake_root / ".env").open("a") as f:
        f.write("MQTT_USERNAME=env-user\nVIDEO_TRANSPORT=webrtc\n")
    s = load_settings(fake_root)
    assert (s.mqtt_username, s.video_transport) == (None, "TBD")
    assert s.gateway_file == fake_root / "ground_station/gateways/gazebo.env"


def test_gateway_can_be_chosen_in_env_file_and_shell_wins(fake_root, monkeypatch):
    write_gateway(fake_root, "gazebo", "MQTT_HOST=100.64.0.9\n")
    with (fake_root / ".env").open("a") as f:
        f.write("GS_GATEWAY=gazebo\n")
    assert load_settings(fake_root).mqtt_host == "100.64.0.9"
    monkeypatch.setenv("MQTT_HOST", "10.1.2.3")
    assert load_settings(fake_root).mqtt_host == "10.1.2.3"


def test_empty_host_in_gateway_file_stops_start(fake_root, monkeypatch):
    write_gateway(fake_root, "physical", "MQTT_HOST=\nMQTT_TLS=true\n")
    monkeypatch.setenv("GS_GATEWAY", "physical")
    with pytest.raises(ConfigError, match="MQTT_HOST boş"):
        load_settings(fake_root)


def test_gateway_file_without_host_does_not_fall_back_to_env_localhost(fake_root, monkeypatch):
    write_gateway(fake_root, "physical", "MQTT_PORT=8883\n")
    monkeypatch.setenv("GS_GATEWAY", "physical")
    with pytest.raises(ConfigError, match="MQTT_HOST boş"):
        load_settings(fake_root)


def test_missing_file_names_the_example(fake_root, monkeypatch):
    write_gateway(fake_root, "physical", "")
    (fake_root / "ground_station/gateways/physical.env").rename(
        fake_root / "ground_station/gateways/physical.env.example")
    monkeypatch.setenv("GS_GATEWAY", "physical")
    with pytest.raises(ConfigError, match="cp ground_station/gateways/physical.env.example"):
        load_settings(fake_root)


@pytest.mark.parametrize("name", ["../secret", "a/b", "x y"])
def test_gateway_name_is_never_a_path(fake_root, monkeypatch, name):
    monkeypatch.setenv("GS_GATEWAY", name)
    with pytest.raises(ConfigError, match="geçersiz"):
        load_settings(fake_root)


def test_only_address_keys_allowed(fake_root, monkeypatch):
    write_gateway(fake_root, "physical", "MQTT_HOST=10.0.0.5\nGS_PHYSICAL_MOTION=allowed\n")
    monkeypatch.setenv("GS_GATEWAY", "physical")
    with pytest.raises(ConfigError, match="GS_PHYSICAL_MOTION"):
        load_settings(fake_root)


def test_physical_motion_only_from_shell(fake_root, monkeypatch):
    with (fake_root / ".env").open("a") as f:
        f.write("GS_PHYSICAL_MOTION=allowed\n")
    assert load_settings(fake_root).physical_motion_allowed is False
    monkeypatch.setenv("GS_PHYSICAL_MOTION", "allowed")
    assert load_settings(fake_root).physical_motion_allowed is True


def test_tls_defaults_and_ca_file(fake_root, monkeypatch):
    (fake_root / "lab_ca.crt").write_text("x")
    write_gateway(fake_root, "physical", "MQTT_HOST=10.0.0.5\nMQTT_TLS=true\nMQTT_CA_FILE=lab_ca.crt\n")
    monkeypatch.setenv("GS_GATEWAY", "physical")
    s = load_settings(fake_root)
    assert (s.mqtt_tls, s.mqtt_port, s.mqtt_ca_file) == (True, 8883, fake_root / "lab_ca.crt")
    write_gateway(fake_root, "physical", "MQTT_HOST=10.0.0.5\nMQTT_TLS=true\nMQTT_CA_FILE=yok.crt\n")
    with pytest.raises(ConfigError, match="MQTT_CA_FILE"):
        load_settings(fake_root)


def test_bad_port(fake_root, monkeypatch):
    write_gateway(fake_root, "gazebo", "MQTT_HOST=10.0.0.5\nMQTT_PORT=abc\n")
    monkeypatch.setenv("GS_GATEWAY", "gazebo")
    with pytest.raises(ConfigError, match="sayı değil"):
        load_settings(fake_root)


def test_committed_endpoint_files_are_valid(repo_root, monkeypatch):
    """fake.env works as is; the examples hold no address (physical TBD) and only allowed keys."""
    for key in list(__import__("os").environ):
        if key.startswith(("MQTT_", "GS_", "VIDEO_")):
            monkeypatch.delenv(key)
    monkeypatch.setenv("ROVER_ID", "ika-dev-test")
    monkeypatch.setenv("GS_GATEWAY", "fake")
    s = load_settings(repo_root)
    assert (s.mqtt_host, s.mqtt_port, s.video_transport) == ("127.0.0.1", 1883, "webrtc")
    from gs_backend.config import GATEWAY_KEYS, read_env_file
    for name in ("gazebo.env.example", "physical.env.example"):
        values = read_env_file(repo_root / "ground_station/gateways" / name)
        assert values["MQTT_HOST"] == "" and set(values) <= set(GATEWAY_KEYS)
    assert read_env_file(repo_root / "ground_station/gateways/physical.env.example")["MQTT_TLS"] == "true"


# ---------------------------------------------------------------- lock + /api/gateway

@pytest.mark.parametrize("name,kind", [("", "env"), ("fake", "fake"), ("gazebo", "gazebo"), ("physical", "physical"),
                                       ("physical-field", "physical"), ("physicalx", "custom"), ("lab", "custom")])
def test_endpoint_kind(name, kind):
    assert endpoint_kind(name) == kind


def test_motion_block_rules(settings):
    phys = replace(settings, gateway="physical")
    assert motion_block(settings, "command_navigate", "fake") is None
    assert motion_block(phys, "command_navigate", None)
    assert motion_block(phys, "command_stop", None) is None
    assert "runtime_mode real" in motion_block(settings, "command_survey_area", "real")
    assert motion_block(replace(phys, physical_motion_allowed=True), "command_navigate", "real") is None


def make_client(settings, contract, **changes):
    transport = RecordingTransport(replace(settings, **changes), contract, RoverState(contract))
    return transport, TestClient(create_app(transport=transport))


def test_physical_gateway_blocks_motion_but_not_stop(settings, contract):
    transport, client = make_client(settings, contract, gateway="physical", mqtt_tls=True,
                                    mqtt_username="op", mqtt_password="gizli-sifre")
    with client:
        for path, body in (("/api/missions/navigate", NAV),
                           ("/api/missions/survey", {"boundary": [{"x_m": 0, "y_m": 0}, {"x_m": 3, "y_m": 0},
                                                                  {"x_m": 3, "y_m": 3}]}),
                           ("/api/missions/return_home", {"reason": "operator_request"})):
            r = client.post(path, json=body)
            assert r.status_code == 409 and r.json()["detail"]["error"] == "PHYSICAL_MOTION_BLOCKED"
        assert transport.published == []
        draft = client.post("/api/drafts", json={"text": "1 2 noktasına git", "source": "typed"}).json()
        assert draft["status"] == "ready"
        r = client.post(f"/api/drafts/{draft['draft_id']}/approve")
        assert r.status_code == 409 and r.json()["detail"]["error"] == "PHYSICAL_MOTION_BLOCKED"
        assert client.post(f"/api/drafts/{draft['draft_id']}/approve").status_code == 409  # still approvable later
        assert transport.published == []
        r = client.post("/api/missions/00000000-0000-4000-8000-000000000000/stop", json={"reason": "operator_request"})
        assert r.status_code == 202 and len(transport.published) == 1
        info = client.get("/api/gateway").json()
        assert info["kind"] == "physical" and info["physical_motion"] == "blocked"
        assert info["mqtt"]["tls"] and info["mqtt"]["login"]
        assert "gizli-sifre" not in json.dumps(info) and "op" != info["mqtt"].get("username")
        kinds = [e["kind"] for e in client.get("/api/events").json()]
        assert "command_refused" in kinds


def test_rover_reporting_real_locks_even_on_other_gateway(settings, contract):
    transport, client = make_client(settings, contract, gateway="gazebo")
    with client:
        transport.state.ingest(contract["telemetry_status"], raw(message({**status_data(), "runtime_mode": "real"})), False)
        r = client.post("/api/missions/navigate", json=NAV)
        assert r.status_code == 409 and "runtime_mode real" in r.json()["detail"]["reason"]
        info = client.get("/api/gateway").json()
        assert info["physical"] and info["mismatch"] and info["rover_runtime_mode"] == "real"


def test_allowed_after_acceptance(settings, contract):
    transport, client = make_client(settings, contract, gateway="physical", physical_motion_allowed=True)
    with client:
        assert client.post("/api/missions/navigate", json=NAV).status_code == 202
        assert client.get("/api/gateway").json()["physical_motion"] == "allowed"


def test_fake_gateway_unchanged(settings, contract):
    transport, client = make_client(settings, contract, gateway="fake")
    with client:
        assert client.post("/api/missions/navigate", json=NAV).status_code == 202
        info = client.get("/api/gateway").json()
        assert (info["name"], info["physical_motion"], info["mismatch"]) == ("fake", "n/a", None)


# ---------------------------------------------------------------- real TLS broker

sys.path.insert(0, str(TOOLS))
from gateway_check import find_program, free_port, make_certs, password_line, try_login  # noqa: E402

MOSQUITTO = find_program("mosquitto")


@pytest.mark.skipif(MOSQUITTO is None or shutil.which("openssl") is None, reason="mosquitto/openssl not found")
def test_backend_logs_in_to_tls_password_broker(settings, contract, tmp_path):
    import getpass

    ca, crt, key = make_certs(tmp_path, "lab")
    other_ca, _, _ = make_certs(tmp_path, "other")
    pw = tmp_path / "pw"
    pw.write_text(password_line("op", "dogru"))
    pw.chmod(0o600)
    port = free_port()
    conf = tmp_path / "m.conf"
    conf.write_text(f"user {getpass.getuser()}\nlistener {port} 127.0.0.1\nallow_anonymous false\npassword_file {pw}\n"
                    f"cafile {ca}\ncertfile {crt}\nkeyfile {key}\n")
    broker = subprocess.Popen([MOSQUITTO, "-c", str(conf)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(0.5)
        good = replace(settings, gateway="physical", mqtt_port=port, mqtt_tls=True, mqtt_ca_file=ca,
                       mqtt_username="op", mqtt_password="dogru")
        transport = RoverTransport(good, contract, RoverState(contract), EventLog())
        transport.start()
        try:
            end = time.time() + 8
            while time.time() < end and not transport.state.broker_connected:
                time.sleep(0.1)
            assert transport.state.broker_connected
        finally:
            transport.stop()
        assert try_login(replace(good, mqtt_password="yanlis"), None, 0)["reason"] == "Not authorized"
        wrong_ca = try_login(replace(good, mqtt_ca_file=other_ca), None, 0)
        assert not wrong_ca["connected"] and "sertifika" in wrong_ca["reason"]
    finally:
        broker.terminate()
        broker.wait(5)
