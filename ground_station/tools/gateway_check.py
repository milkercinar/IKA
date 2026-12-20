#!/usr/bin/env python3
"""Gateway endpoint check and rehearsal (GS-GATEWAY-ENDPOINT-001, W10, EXP_GCS_007).

W10 goal: moving the Ground Station to the physical Rover Gateway must be a
configuration change only (GS_GATEWAY=<name> -> ground_station/gateways/<name>.env),
with the UI contract (HTTP routes, WebSocket messages, screen) unchanged.

Two uses, both from the repository root:

  check      Before connecting to a Gateway (e.g. the first physical test in W11):
             reads the same settings the backend would use and checks, without
             sending a single command: endpoint file -> TCP reach -> MQTT login
             (user/password, TLS) -> rover heard (telemetry/status, runtime_mode)
             -> video address -> optionally the running backend's /api/gateway.

               GS_GATEWAY=physical uv run --project ground_station/backend python ground_station/tools/gateway_check.py check

  rehearsal  Proof on one computer that only the configuration changes. It starts
             its own mosquitto with two listeners, like a rover would have:
               - a plain local listener for the rover side (the Fake Rover here,
                 the rover_gateway on the real rover), 127.0.0.1 only;
               - a "remote" listener with TLS (own lab CA) + user/password for the
                 Ground Station.
             Then it starts the real backend several times with different endpoint
             files and checks each through the HTTP API:
               R1 fake endpoint (plain)       : connected, commands work
               R2 physical-rehearsal (TLS+pw) : connected, same snapshot/route shape,
                                                motion BLOCKED (409), nothing reaches the
                                                rover, Stop still works
               R3 same + GS_PHYSICAL_MOTION=allowed : motion command reaches the rover
               R4 wrong password              : clear "login refused", no connection
               R5 TLS with the wrong CA       : clear "certificate" error, no connection
               R6 physical file with empty host : backend refuses to start, says why
             Temporary files go to a temp folder and ground_station/gateways/*-rehearsal.env
             (git-ignored), removed at the end.

               uv run --project ground_station/backend python ground_station/tools/gateway_check.py rehearsal --out /tmp/gw.jsonl
               uv run --project ground_station/backend python ground_station/tools/gateway_check.py report --out /tmp/gw.jsonl

Needs: mosquitto (Mac: brew install mosquitto), openssl, uv. Simulation evidence
only: a Fake Rover plays the rover side; no safety claim.
Exit code 0 = all checks passed, 1 = a check failed, 2 = could not run.
"""

from __future__ import annotations

import argparse
import base64
import getpass
import hashlib
import json
import os
import secrets
import shutil
import signal
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from dataclasses import replace
from pathlib import Path

import paho.mqtt.client as mqtt

from gs_backend.config import ConfigError, Settings, find_repo_root, load_settings, read_env_file
from gs_backend.contract import Contract
from gs_backend.transport import setup_tls

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gs_e2e_check import Api, Run, wait_for  # noqa: E402  (same folder)

# ---- thresholds, fixed before the runs (EXP_GCS_007, 2026-12-02) ----
CONNECT_TIMEOUT_S = 8.0      # MQTT login answer
ROVER_HEARD_S = 12.0         # telemetry/status is retained and re-sent every few seconds
BACKEND_UP_S = 25.0          # backend process start -> /api/health answers
BROKER_UP_S = 10.0           # backend -> broker connected after start
COMMAND_ARRIVE_S = 3.0       # command POST -> seen by the rover-side listener
ANSWER_S = 10.0              # command -> first mission_status from the Fake Rover
REHEARSAL_GATEWAY = "physical-rehearsal"
PHASE_NAMES = {
    "check": "Gateway ön kontrol",
    "R1": "R1 fake (düz)",
    "R2": "R2 fiziksel prova (TLS+şifre)",
    "R3": "R3 fiziksel, hareket izni açık",
    "R4": "R4 yanlış şifre",
    "R5": "R5 yanlış sertifika",
    "R6": "R6 adres boş",
    "R7": "R7 arayüz sözleşmesi",
}


# ---------------------------------------------------------------- check

def mqtt_client(settings: Settings, name: str) -> mqtt.Client:
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"{name}-{secrets.token_hex(3)}")
    if settings.mqtt_username:
        client.username_pw_set(settings.mqtt_username, settings.mqtt_password)
    if settings.mqtt_tls:
        setup_tls(client, settings)
    return client


def try_login(settings: Settings, status_topic: str | None, heard_s: float) -> dict:
    """Connect once (no reconnect), optionally wait for the rover's status. Sends nothing."""
    result: dict = {"connected": False, "reason": None, "status": None}
    connected, heard = threading.Event(), threading.Event()
    client = mqtt_client(settings, "gs-gateway-check")

    def on_connect(c, _u, _f, rc, _p):
        result["reason"] = str(rc)
        if not rc.is_failure:
            result["connected"] = True
            if status_topic:
                c.subscribe(status_topic, qos=1)
        connected.set()

    def on_message(_c, _u, msg):
        try:
            result["status"] = json.loads(msg.payload)
        except ValueError:
            return
        heard.set()

    client.on_connect, client.on_message = on_connect, on_message
    try:
        client.connect(settings.mqtt_host, settings.mqtt_port, keepalive=10)
    except ssl.SSLError as exc:
        result["reason"] = f"TLS/sertifika hatası: {exc.reason or exc}"
        return result
    except OSError as exc:
        result["reason"] = f"bağlanılamadı: {exc}"
        return result
    client.loop_start()
    try:
        if not connected.wait(CONNECT_TIMEOUT_S):
            result["reason"] = result["reason"] or "broker yanıt vermedi"
        elif result["connected"] and status_topic:
            heard.wait(heard_s)
    finally:
        client.disconnect()
        client.loop_stop()
    return result


def check(run: Run, settings: Settings, backend: str | None, rover_s: float = ROVER_HEARD_S) -> bool:
    contract = Contract(settings.repo_root, settings.rover_id)
    where = f"{settings.mqtt_host}:{settings.mqtt_port}"
    run.check("C1", "Gateway ayarı okundu", True,
              f"{settings.gateway or '.env'} -> {where}, TLS {'açık' if settings.mqtt_tls else 'kapalı'}, "
              f"şifre {'var' if settings.mqtt_username else 'yok'}, rover_id {settings.rover_id}")

    t0 = time.monotonic()
    try:
        with socket.create_connection((settings.mqtt_host, settings.mqtt_port), timeout=3):
            pass
        tcp_ok, tcp_detail = True, f"{where} açık ({(time.monotonic() - t0) * 1000:.0f} ms)"
    except OSError as exc:
        tcp_ok, tcp_detail = False, f"{where}: {exc} (adres, port, Tailscale/özel ağ?)"
    if not run.check("C2", "Broker adresine ağdan ulaşılıyor", tcp_ok, tcp_detail):
        return False

    login = try_login(settings, contract["telemetry_status"].path, rover_s)
    if not run.check("C3", "MQTT girişi (şifre/TLS)", login["connected"], login["reason"] or ""):
        return False

    status = login["status"]
    mode = (status or {}).get("data", {}).get("runtime_mode")
    run.check("C4", "Rover duyuldu (telemetry/status)", status is not None,
              f"runtime_mode {mode}" if status else f"{rover_s:.0f} sn içinde durum mesajı yok (Gateway açık mı, ROVER_ID aynı mı?)")
    from gs_backend.gateway import mode_mismatch
    mismatch = mode_mismatch(settings, mode)
    if mismatch:
        print(f"  [UYARI] {mismatch}", flush=True)

    if settings.video_transport.lower() == "webrtc":
        ok, detail = video_reachable(settings.video_url)
        run.check("C5", "Video adresi (WHEP) yanıt veriyor", ok, detail)
    else:
        run.check("C5", "Video adresi", True, f"VIDEO_TRANSPORT={settings.video_transport}: video yok, kontrol atlandı")

    if backend:
        api = Api(backend)
        try:
            info = api.get("/api/gateway")
        except (urllib.error.URLError, OSError) as exc:
            run.check("C6", "Çalışan backend aynı Gateway'e bağlı", False, f"{backend}: {exc}")
        else:
            same = (info["mqtt"]["host"], info["mqtt"]["port"]) == (settings.mqtt_host, settings.mqtt_port)
            run.check("C6", "Çalışan backend aynı Gateway'e bağlı", same and info["mqtt"]["connected"],
                      f"backend: {info['name']} {info['mqtt']['host']}:{info['mqtt']['port']}, "
                      f"bağlı {info['mqtt']['connected']}, fiziksel hareket {info['physical_motion']}")
    return run.passed()


def video_reachable(url: str) -> tuple[bool, str]:
    """Any HTTP answer from the WHEP address means the video server is there."""
    req = urllib.request.Request(url, method="OPTIONS")
    try:
        with urllib.request.urlopen(req, timeout=3) as r:
            return True, f"{url} -> HTTP {r.status}"
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False, f"{url} -> 404: sunucu var ama bu yolda yayın yok (kamera açık mı?)"
        return e.code < 500, f"{url} -> HTTP {e.code}"
    except (urllib.error.URLError, OSError) as exc:
        return False, f"{url}: {exc}"


# ---------------------------------------------------------------- rehearsal helpers

def find_program(name: str) -> str | None:
    candidates = [os.environ.get(name.upper()), shutil.which(name), f"/opt/homebrew/sbin/{name}",
                  f"/usr/local/sbin/{name}", f"/usr/sbin/{name}"]
    return next((c for c in candidates if c and Path(c).is_file()), None)


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def password_line(user: str, password: str) -> str:
    """mosquitto 2.x password file line ($7$ = PBKDF2-SHA512), same as mosquitto_passwd makes."""
    salt = secrets.token_bytes(12)
    digest = hashlib.pbkdf2_hmac("sha512", password.encode(), salt, 101)
    return f"{user}:$7$101${base64.b64encode(salt).decode()}${base64.b64encode(digest).decode()}\n"


def make_certs(folder: Path, name: str = "lab") -> tuple[Path, Path, Path]:
    """A throw-away lab CA and a server certificate for 127.0.0.1/localhost (openssl, also LibreSSL)."""
    ca_key, ca_crt = folder / f"{name}_ca.key", folder / f"{name}_ca.crt"
    key, csr, crt = folder / f"{name}_server.key", folder / f"{name}_server.csr", folder / f"{name}_server.crt"
    ext = folder / f"{name}_san.cnf"
    ext.write_text("subjectAltName=IP:127.0.0.1,DNS:localhost\nbasicConstraints=CA:FALSE\n")
    quiet = {"stdout": subprocess.DEVNULL, "stderr": subprocess.PIPE, "check": True}
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "2",
                    "-subj", f"/CN=IKA {name} CA", "-keyout", str(ca_key), "-out", str(ca_crt)], **quiet)
    subprocess.run(["openssl", "req", "-newkey", "rsa:2048", "-nodes", "-subj", "/CN=127.0.0.1",
                    "-keyout", str(key), "-out", str(csr)], **quiet)
    subprocess.run(["openssl", "x509", "-req", "-in", str(csr), "-CA", str(ca_crt), "-CAkey", str(ca_key),
                    "-CAcreateserial", "-days", "2", "-extfile", str(ext), "-out", str(crt)], **quiet)
    return ca_crt, crt, key


class Rehearsal:
    """Owns every process and temp file of one rehearsal; stop() cleans up."""

    def __init__(self, root: Path, rover_id: str, user: str = "gs_operator"):
        self.root, self.rover_id, self.user = root, rover_id, user
        self.tmp = Path(tempfile.mkdtemp(prefix="ika_gw_"))
        self.password = secrets.token_urlsafe(12)
        self.procs: list[subprocess.Popen] = []
        self.gateway_files: list[Path] = []
        self.local_port, self.tls_port = free_port(), free_port()
        self.ca = self.wrong_ca = None

    # -- processes
    def start_broker(self, mosquitto: str) -> None:
        self.ca, crt, key = make_certs(self.tmp, "lab")
        self.wrong_ca, _, _ = make_certs(self.tmp, "other")
        pw = self.tmp / "passwords"
        pw.write_text(password_line(self.user, self.password))
        pw.chmod(0o600)
        conf = self.tmp / "mosquitto.conf"
        conf.write_text(
            # "user": when started as root (Linux CI), stay this user so the 0600 files stay readable;
            # without root (macOS) mosquitto ignores it.
            f"user {getpass.getuser()}\nper_listener_settings true\n"
            f"listener {self.local_port} 127.0.0.1\nallow_anonymous true\nset_tcp_nodelay true\n"
            f"listener {self.tls_port} 127.0.0.1\nallow_anonymous false\npassword_file {pw}\n"
            f"cafile {self.ca}\ncertfile {crt}\nkeyfile {key}\nset_tcp_nodelay true\n"
        )
        log = (self.tmp / "mosquitto.log").open("w")
        self.procs.append(subprocess.Popen([mosquitto, "-c", str(conf)], stdout=log, stderr=subprocess.STDOUT))
        ok, _ = wait_for(lambda: port_open(self.local_port) and port_open(self.tls_port), 5.0)
        if not ok:
            raise RuntimeError(f"mosquitto açılmadı, günlük: {self.tmp / 'mosquitto.log'}")

    def start_fake_rover(self) -> None:
        env = {**os.environ, "ROVER_ID": self.rover_id, "ROVER_MODE": "fake",
               "MQTT_HOST": "127.0.0.1", "MQTT_PORT": str(self.local_port), "MQTT_USERNAME": "", "MQTT_PASSWORD": ""}
        log = (self.tmp / "fake_rover.log").open("w")
        cmd = ["uv", "run", "--project", str(self.root / "ros2_ws/src/rover_mock/standalone"), "--locked", "--quiet",
               "rover-mock", "--home", "0,0"]
        self.procs.append(subprocess.Popen(cmd, cwd=self.root, env=env, stdout=log, stderr=subprocess.STDOUT))

    def gateway_file(self, name: str, lines: dict[str, str]) -> None:
        path = self.root / "ground_station/gateways" / f"{name}.env"
        path.write_text("# temporary, made by gateway_check.py rehearsal; removed at the end\n" +
                        "".join(f"{k}={v}\n" for k, v in lines.items()))
        self.gateway_files.append(path)

    def backend(self, gateway: str, extra: dict[str, str] | None = None) -> tuple[subprocess.Popen, str, Path]:
        port = free_port()
        env = {k: v for k, v in os.environ.items() if not k.startswith(("MQTT_", "GS_", "VIDEO_"))}
        env.update({"GS_GATEWAY": gateway, "GS_HTTP_PORT": str(port), "GS_EVENT_LOG": "off", "GS_DB": "off",
                    "ROVER_ID": self.rover_id, **(extra or {})})
        log_path = self.tmp / f"backend_{gateway}_{port}.log"
        proc = subprocess.Popen([sys.executable, "-c", "from gs_backend.main import run; run()"],
                                cwd=self.root, env=env, stdout=log_path.open("w"), stderr=subprocess.STDOUT)
        self.procs.append(proc)
        return proc, f"http://127.0.0.1:{port}", log_path

    def settings_for(self, gateway: str) -> Settings:
        saved = {k: os.environ.pop(k) for k in list(os.environ) if k.startswith(("MQTT_", "GS_", "VIDEO_"))}
        try:
            os.environ["GS_GATEWAY"] = gateway
            return replace(load_settings(self.root), rover_id=self.rover_id)
        finally:
            os.environ.pop("GS_GATEWAY", None)
            os.environ.update(saved)

    def stop_proc(self, proc: subprocess.Popen) -> None:
        if proc.poll() is None:
            proc.send_signal(signal.SIGINT)
            try:
                proc.wait(8)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()

    def stop(self) -> None:
        for proc in reversed(self.procs):
            self.stop_proc(proc)
        for path in self.gateway_files:
            path.unlink(missing_ok=True)


def port_open(port: int) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.5):
            return True
    except OSError:
        return False


class RoverSide:
    """Listens on the rover-side (plain, local) listener: which commands really reached the rover."""

    def __init__(self, port: int, contract: Contract):
        self.commands: list[str] = []
        self.status: dict | None = None
        self.lock = threading.Lock()
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"rover-side-{secrets.token_hex(3)}")
        paths = {contract[k].path: k for k in ("command_navigate", "command_survey_area",
                                               "command_stop", "command_return_home")}
        self.paths = paths

        def on_connect(c, _u, _f, _rc, _p):
            for path in paths:
                c.subscribe(path, qos=1)

        def on_message(_c, _u, msg):
            with self.lock:
                self.commands.append(paths.get(msg.topic, msg.topic))

        self.client.on_connect, self.client.on_message = on_connect, on_message
        self.client.connect("127.0.0.1", port)
        self.client.loop_start()

    def count(self, key: str) -> int:
        with self.lock:
            return self.commands.count(key)

    def close(self) -> None:
        self.client.disconnect()
        self.client.loop_stop()


def backend_up(api: Api) -> bool:
    def health():
        try:
            return api.get("/api/health")
        except (urllib.error.URLError, OSError):
            return None
    return wait_for(health, BACKEND_UP_S, 0.3)[0] is not None


def broker_connected(api: Api, timeout: float = BROKER_UP_S):
    return wait_for(lambda: (api.get("/api/health") or {}).get("broker_connected"), timeout, 0.3)


def rover_heard(api: Api, timeout: float = ROVER_HEARD_S):
    return wait_for(lambda: api.topic("telemetry_status"), timeout, 0.3)


def shape(value, depth: int = 0):
    """Key structure of a JSON value (no values): used to compare what the screen receives."""
    if isinstance(value, dict) and depth < 2:
        return {k: shape(v, depth + 1) for k, v in sorted(value.items()) if k not in ("topics", "rejected")}
    return "*"  # values (and null-before-first-message) may differ; field names must not


def log_tail(path: Path, n: int = 5) -> str:
    try:
        lines = [l for l in path.read_text(errors="replace").splitlines() if l.strip()]
    except OSError:
        return ""
    return " / ".join(lines[-n:])


# ---------------------------------------------------------------- rehearsal

def rehearsal(out: Path | None) -> int:
    root = find_repo_root()
    mosquitto = find_program("mosquitto")
    if not mosquitto or not shutil.which("openssl") or not shutil.which("uv"):
        print("mosquitto, openssl ve uv gerekli (Mac: brew install mosquitto)", file=sys.stderr)
        return 2
    try:
        rover_id = load_settings(root).rover_id
    except ConfigError:
        rover_id = "ika-dev-rehearsal"
    rh = Rehearsal(root, rover_id)
    print(f"Prova klasörü: {rh.tmp}  (rover_id {rover_id})", flush=True)
    all_ok = True
    try:
        rh.start_broker(mosquitto)
        rh.start_fake_rover()
        contract = Contract(root, rover_id)
        side = RoverSide(rh.local_port, contract)
        # The rover side uses the plain local listener; the Ground Station uses only these files.
        rh.gateway_file("fake-rehearsal", {"MQTT_HOST": "127.0.0.1", "MQTT_PORT": str(rh.local_port),
                                           "VIDEO_TRANSPORT": "TBD"})
        rh.gateway_file(REHEARSAL_GATEWAY, {
            "MQTT_HOST": "127.0.0.1", "MQTT_PORT": str(rh.tls_port), "MQTT_TLS": "true",
            "MQTT_CA_FILE": str(rh.ca), "MQTT_USERNAME": rh.user, "MQTT_PASSWORD": rh.password,
            "VIDEO_TRANSPORT": "TBD"})
        rh.gateway_file("physical-wrongpw", {
            "MQTT_HOST": "127.0.0.1", "MQTT_PORT": str(rh.tls_port), "MQTT_TLS": "true",
            "MQTT_CA_FILE": str(rh.ca), "MQTT_USERNAME": rh.user, "MQTT_PASSWORD": "yanlis-" + rh.password})
        rh.gateway_file("physical-wrongca", {
            "MQTT_HOST": "127.0.0.1", "MQTT_PORT": str(rh.tls_port), "MQTT_TLS": "true",
            "MQTT_CA_FILE": str(rh.wrong_ca), "MQTT_USERNAME": rh.user, "MQTT_PASSWORD": rh.password})
        rh.gateway_file("physical-empty", {"MQTT_HOST": "", "MQTT_PORT": "8883", "MQTT_TLS": "true"})

        shapes = {}
        # ---- R1 fake endpoint (plain)
        run = Run("R1", out)
        proc, base, log_path = rh.backend("fake-rehearsal")
        api = Api(base)
        if run.check("R1.1", "Backend açıldı (GS_GATEWAY=fake-rehearsal)", up := backend_up(api), "" if up else log_tail(log_path, 3)):
            _, t = broker_connected(api)
            run.check("R1.2", "Broker'a bağlandı", bool((api.get("/api/health") or {}).get("broker_connected")),
                      f"{t:.1f} sn")
            heard, t = rover_heard(api)
            run.check("R1.3", "Rover ekranda (telemetry/status)", bool(heard), f"{t:.1f} sn")
            info = api.get("/api/gateway")
            run.check("R1.4", "/api/gateway doğru", info["kind"] == "fake" and info["physical_motion"] == "n/a"
                      and not info["mqtt"]["tls"], f"{info['name']} {info['mqtt']['host']}:{info['mqtt']['port']}")
            before = side.count("command_navigate")
            status, body = api.navigate(1.0, 0.0)
            arrived_ok = wait_for(lambda: side.count("command_navigate") > before, COMMAND_ARRIVE_S)[0]
            mid = (body or {}).get("mission_id")
            answered = wait_for(lambda: (api.mission(mid) or {}).get("state"), ANSWER_S)[0] if mid else None
            run.check("R1.5", "Hedef komutu rovera ulaştı ve yanıt geldi", status == 202 and bool(arrived_ok) and bool(answered),
                      f"HTTP {status}, rover durumu {answered}")
            if mid:
                api.call("POST", f"/api/missions/{mid}/stop", {"reason": "operator_request"})
            shapes["R1"] = (shape(api.get("/api/rover")), sorted(api.get("/api/health")), sorted(info))
        rh.stop_proc(proc)
        all_ok &= run.passed()

        # ---- R2 physical rehearsal: TLS + password, motion locked
        run = Run("R2", out)
        proc, base, log_path = rh.backend(REHEARSAL_GATEWAY)
        api = Api(base)
        if run.check("R2.1", f"Backend açıldı (GS_GATEWAY={REHEARSAL_GATEWAY})", up := backend_up(api), "" if up else log_tail(log_path, 3)):
            _, t = broker_connected(api)
            run.check("R2.2", "TLS + şifre ile broker'a bağlandı",
                      bool((api.get("/api/health") or {}).get("broker_connected")), f"{t:.1f} sn")
            heard, t = rover_heard(api)
            run.check("R2.3", "Aynı rover ekranda", bool(heard), f"{t:.1f} sn")
            info = api.get("/api/gateway")
            run.check("R2.4", "/api/gateway: fiziksel, TLS, şifre, kilit",
                      info["kind"] == "physical" and info["mqtt"]["tls"] and info["mqtt"]["login"]
                      and info["physical_motion"] == "blocked" and "password" not in json.dumps(info).lower(),
                      f"{info['name']}, TLS {info['mqtt']['tls']}, kilit {info['physical_motion']}, uyarı: {info['mismatch']}")
            before = {k: side.count(k) for k in side.paths.values()}
            refused = [api.navigate(1.0, 0.0),
                       api.survey([(0, 0), (3, 0), (3, 3), (0, 3)]),
                       api.call("POST", "/api/missions/return_home", {"reason": "operator_request"})]
            codes = [(s, api.error_code(b)) for s, b in refused]
            time.sleep(1.0)
            leaked = sum(side.count(k) - before[k] for k in before)
            run.check("R2.5", "Hareket komutları kilitli (409), rovera hiçbir şey gitmedi",
                      all(c == (409, "PHYSICAL_MOTION_BLOCKED") for c in codes) and leaked == 0,
                      f"{codes}, rovera giden {leaked}")
            d_status, draft = api.call("POST", "/api/drafts", {"text": "1 2 noktasına git", "source": "typed"})
            a_status, a_body = (api.call("POST", f"/api/drafts/{draft['draft_id']}/approve")
                                if d_status == 201 and draft.get("status") == "ready" else (None, None))
            run.check("R2.6", "Onaylanan taslak da kilitli", a_status == 409 and api.error_code(a_body) == "PHYSICAL_MOTION_BLOCKED",
                      f"taslak {d_status}/{(draft or {}).get('status')}, onay {a_status} {api.error_code(a_body)}")
            stop_before = side.count("command_stop")
            s_status, _ = api.call("POST", "/api/missions/00000000-0000-4000-8000-000000000000/stop",
                                   {"reason": "operator_request"})
            run.check("R2.7", "Dur komutu kilitli değil, rovera ulaştı",
                      s_status == 202 and bool(wait_for(lambda: side.count("command_stop") > stop_before, COMMAND_ARRIVE_S)[0]),
                      f"HTTP {s_status}")
            events = [e for e in api.events() if e["kind"] == "command_refused"]
            run.check("R2.8", "Olay kaydında Türkçe kilit nedeni", any("Fiziksel hareket kilitli" in e["text"] for e in events),
                      events[-1]["text"][:90] if events else "olay yok")
            shapes["R2"] = (shape(api.get("/api/rover")), sorted(api.get("/api/health")), sorted(info))
        rh.stop_proc(proc)
        all_ok &= run.passed()

        # ---- R3 physical + GS_PHYSICAL_MOTION=allowed (only from the shell)
        run = Run("R3", out)
        proc, base, log_path = rh.backend(REHEARSAL_GATEWAY, {"GS_PHYSICAL_MOTION": "allowed"})
        api = Api(base)
        if run.check("R3.1", "Backend açıldı (GS_PHYSICAL_MOTION=allowed)", up := backend_up(api), "" if up else log_tail(log_path, 3)):
            broker_connected(api)
            rover_heard(api)
            info = api.get("/api/gateway")
            run.check("R3.2", "/api/gateway: kilit açık", info["physical_motion"] == "allowed", info["physical_motion"])
            before = side.count("command_navigate")
            status, body = api.navigate(1.0, 0.0)
            arrived_ok = wait_for(lambda: side.count("command_navigate") > before, COMMAND_ARRIVE_S)[0]
            mid = (body or {}).get("mission_id")
            answered = wait_for(lambda: (api.mission(mid) or {}).get("state"), ANSWER_S)[0] if mid else None
            run.check("R3.3", "Hedef komutu TLS üzerinden rovera ulaştı, yanıt geldi",
                      status == 202 and bool(arrived_ok) and bool(answered), f"HTTP {status}, rover durumu {answered}")
            if mid:
                api.call("POST", f"/api/missions/{mid}/stop", {"reason": "operator_request"})
        rh.stop_proc(proc)
        all_ok &= run.passed()

        # ---- R4 wrong password / R5 wrong CA: backend stays up, never connects, check says why
        for phase, gateway, title, expect in (
            ("R4", "physical-wrongpw", "Yanlış şifre", ("Not authorized", "Bad user name or password")),
            ("R5", "physical-wrongca", "Yanlış sertifika (başka CA)", ("TLS", "sertifika", "certificate")),
        ):
            run = Run(phase, out)
            proc, base, log_path = rh.backend(gateway)
            api = Api(base)
            if run.check(f"{phase}.1", f"Backend açıldı ({title.lower()})", up := backend_up(api), "" if up else log_tail(log_path, 3)):
                time.sleep(3.0)
                connected = bool((api.get("/api/health") or {}).get("broker_connected"))
                status, _ = api.navigate(1.0, 0.0)
                run.check(f"{phase}.2", "Bağlanmadı, komut gönderilmedi", not connected and status in (409, 503),
                          f"broker_connected {connected}, komut HTTP {status}")
                login = try_login(rh.settings_for(gateway), None, 0)
                reason = login["reason"] or ""
                run.check(f"{phase}.3", "Ön kontrol nedeni açıkça söylüyor", not login["connected"]
                          and any(e.lower() in reason.lower() for e in expect), reason[:100])
            rh.stop_proc(proc)
            all_ok &= run.passed()

        # ---- R6 physical file with an empty host: refuse to start, never guess
        run = Run("R6", out)
        proc, base, log_path = rh.backend("physical-empty")
        try:
            code = proc.wait(BACKEND_UP_S)
        except subprocess.TimeoutExpired:
            code = None
        text = log_path.read_text(errors="replace")
        run.check("R6.1", "Adres boşken backend açılmadı, nedeni yazdı", code not in (None, 0) and "MQTT_HOST boş" in text,
                  f"çıkış kodu {code}; {log_tail(log_path, 1)[:110]}")
        all_ok &= run.passed()

        # ---- R7 the UI contract did not change between endpoints
        run = Run("R7", out)
        same = "R1" in shapes and "R2" in shapes and shapes["R1"] == shapes["R2"]
        run.check("R7.1", "Ekranın aldığı veri yapısı iki Gateway'de aynı", same,
                  "/api/rover, /api/health ve /api/gateway alanları aynı" if same else f"{shapes}")
        all_ok &= run.passed()
        side.close()
    except (RuntimeError, subprocess.CalledProcessError) as exc:
        print(f"Prova çalıştırılamadı: {exc}", file=sys.stderr)
        return 2
    finally:
        rh.stop()
    return 0 if all_ok else 1


# ---------------------------------------------------------------- report / main

def report(out: Path, md: Path | None) -> int:
    items = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines() if line.strip()]
    ok = sum(i["ok"] for i in items)
    lines = ["| Aşama | No | Kontrol | Sonuç | Ayrıntı |", "|---|---|---|---|---|"]
    for i in items:
        detail = i["detail"].replace("|", "/")
        lines.append(f"| {PHASE_NAMES.get(i['phase'], i['phase'])} | {i['id']} | {i['title']} | "
                     f"{'GEÇTİ' if i['ok'] else 'KALDI'} | {detail} |")
    table = "\n".join(lines)
    print(table)
    print(f"\nToplam: {ok}/{len(items)} geçti")
    if md:
        md.write_text(table + f"\n\nToplam: {ok}/{len(items)} geçti\n", encoding="utf-8")
    return 0 if items and ok == len(items) else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("mode", choices=["check", "rehearsal", "report"])
    parser.add_argument("--out", type=Path, help="append results here (JSON lines)")
    parser.add_argument("--md", type=Path, help="report: also write the table here")
    parser.add_argument("--backend", help="check: also compare a running backend, e.g. http://127.0.0.1:8000")
    args = parser.parse_args()
    if args.mode == "report":
        if not args.out or not args.out.exists():
            print("--out sonuç dosyası yok", file=sys.stderr)
            return 2
        return report(args.out, args.md)
    if args.mode == "rehearsal":
        return rehearsal(args.out)
    try:
        settings = load_settings()
    except ConfigError as exc:
        print(f"Ayar hatası: {exc}", file=sys.stderr)
        return 2
    return 0 if check(Run("check", args.out), settings, args.backend) else 1


if __name__ == "__main__":
    sys.exit(main())
