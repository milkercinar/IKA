#!/usr/bin/env python3
"""Start the Ground Station with one command, the same way on macOS, Linux and Windows.

Standard library only. From the repository root:

    uv run --no-project python ground_station/tools/gs_start.py                 # Fake Rover (default)
    uv run --no-project python ground_station/tools/gs_start.py --sunum         # presentation mode
    uv run --no-project python ground_station/tools/gs_start.py --gateway gazebo   # Gazebo machine

What it opens (each only if it is not already running):
  broker      local mosquitto with tools/mosquitto_dev.conf, when the gateway's broker is
              127.0.0.1 and nothing answers on its port (fake only; Gazebo/physical brokers
              belong to the rover side and are never started here)
  rover       the Fake Rover (gateway fake only)
  camera      MediaMTX + fake camera, when mediamtx is installed (gateway fake only)
  backend     GS_GATEWAY=<gateway> gs-backend on port 8000. If 8000 already answers, that
              backend is reused: two backends for the same rover share one MQTT client id
              and keep pushing each other off the broker.
  screen      npm run dev (port 5173); `npm ci` first if node_modules is missing
then opens the browser. Ctrl+C stops only what this tool started. It never touches ROS,
Gazebo, Docker or other programs. Output of each part goes to logs/gs_start/<part>.log.
"""
from __future__ import annotations

import argparse
import os
import shutil
import signal
import socket
import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BACKEND = ROOT / "ground_station" / "backend"
FRONTEND = ROOT / "ground_station" / "frontend"
ROVER = ROOT / "ros2_ws" / "src" / "rover_mock" / "standalone"
LOGS = ROOT / "logs" / "gs_start"
WINDOWS = os.name == "nt"
SCREEN_URL = "http://127.0.0.1:5173"
BACKEND_URL = "http://127.0.0.1:8000"


def say(text: str) -> None:
    print(text, flush=True)


def stop(text: str) -> None:
    say("DUR: " + text)
    sys.exit(1)


def read_env(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()
    return values


def port_open(host: str, port: int, timeout: float = 1.5) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def answers(url: str) -> bool:
    try:
        with urllib.request.urlopen(url, timeout=2) as r:
            return r.status < 500
    except Exception:
        return False


def find_mosquitto() -> str | None:
    found = shutil.which("mosquitto")
    if found:
        return found
    candidates = [
        "/opt/homebrew/sbin/mosquitto",
        "/usr/local/sbin/mosquitto",
        "/usr/sbin/mosquitto",
        r"C:\Program Files\mosquitto\mosquitto.exe",
        r"C:\Program Files (x86)\mosquitto\mosquitto.exe",
    ]
    return next((c for c in candidates if Path(c).is_file()), None)


def install_hint(tool: str) -> str:
    hints = {
        "uv": ("brew install uv", "curl -LsSf https://astral.sh/uv/install.sh | sh",
               "winget install astral-sh.uv"),
        "npm": ("brew install node", "sudo apt install nodejs npm (ya da nodejs.org)",
                "winget install OpenJS.NodeJS.LTS"),
        "mosquitto": ("brew install mosquitto", "sudo apt install mosquitto",
                      "winget install EclipseFoundation.Mosquitto"),
        "mediamtx": ("brew install mediamtx ffmpeg", "github.com/bluenviron/mediamtx/releases + sudo apt install ffmpeg",
                     "github.com/bluenviron/mediamtx/releases + winget install Gyan.FFmpeg"),
    }
    mac, linux, win = hints[tool]
    if WINDOWS:
        return win
    return mac if sys.platform == "darwin" else linux


class Parts:
    """The programs this tool started; Ctrl+C stops only these."""

    def __init__(self) -> None:
        self.items: list[tuple[str, subprocess.Popen]] = []
        LOGS.mkdir(parents=True, exist_ok=True)

    def start(self, name: str, cmd: list[str], cwd: Path, env: dict[str, str] | None = None) -> subprocess.Popen:
        log = open(LOGS / f"{name}.log", "w", encoding="utf-8", errors="replace")
        kwargs: dict = {"cwd": str(cwd), "stdout": log, "stderr": subprocess.STDOUT,
                        "stdin": subprocess.DEVNULL, "env": {**os.environ, **(env or {})}}
        if WINDOWS:
            kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
        else:
            kwargs["start_new_session"] = True
        proc = subprocess.Popen(cmd, **kwargs)
        self.items.append((name, proc))
        say(f"  {name}: açıldı (günlük: logs/gs_start/{name}.log)")
        return proc

    def check_alive(self) -> str | None:
        for name, proc in self.items:
            if proc.poll() is not None:
                return name
        return None

    def stop_all(self) -> None:
        # A second Ctrl+C (uv passes it on too) must not cut the shutdown short.
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        for name, proc in reversed(self.items):
            if proc.poll() is not None:
                continue
            if WINDOWS:
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                try:
                    os.killpg(proc.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
        for name, proc in self.items:
            try:
                proc.wait(timeout=8)
            except subprocess.TimeoutExpired:
                if not WINDOWS:
                    try:
                        os.killpg(proc.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
            say(f"  {name}: kapandı")


def tail(name: str, lines: int = 15) -> str:
    path = LOGS / f"{name}.log"
    if not path.is_file():
        return ""
    return "\n".join(path.read_text(encoding="utf-8", errors="replace").splitlines()[-lines:])


def wait_for(check, seconds: float, parts: Parts) -> bool:
    deadline = time.time() + seconds
    while time.time() < deadline:
        if check():
            return True
        dead = parts.check_alive()
        if dead:
            stop(f"{dead} kapandı.\n{tail(dead)}")
        time.sleep(0.5)
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="TURAN Ground: tek komutla aç (Mac, Linux, Windows)")
    parser.add_argument("--gateway", default="fake", help="fake (varsayılan), gazebo, physical: ground_station/gateways/<ad>.env")
    parser.add_argument("--broker", help="broker adresi (gateway dosyasındaki MQTT_HOST yerine)")
    parser.add_argument("--sunum", action="store_true", help="Fake Rover sunum düzeni: şüpheli noktalı senaryo, 2x hız, RTK")
    parser.add_argument("--no-browser", action="store_true", help="tarayıcıyı açma")
    parser.add_argument("--no-camera", action="store_true", help="sahte kamerayı açma")
    args = parser.parse_args()
    signal.signal(signal.SIGINT, signal.default_int_handler)  # Ctrl+C, even if a parent ignored it
    if not WINDOWS:  # closing the terminal or `kill` stops the parts too
        signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
        signal.signal(signal.SIGHUP, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
    fake = args.gateway == "fake"

    say(f"== 1/5 Denetim ({sys.platform}, {ROOT}) ==")
    for tool in ("uv", "npm"):
        if not shutil.which(tool):
            stop(f"{tool} yok. Kur: {install_hint(tool)}")
    if not (ROOT / ".env").is_file():
        stop(".env yok. Depo kökünde: compatibility/env/<senin adın>.env.example dosyasını .env adıyla kopyala.")
    gw_file = ROOT / "ground_station" / "gateways" / f"{args.gateway}.env"
    example = gw_file.with_name(gw_file.name + ".example")
    if not gw_file.is_file():
        if not example.is_file():
            stop(f"{gw_file.relative_to(ROOT)} yok (bilinen adlar: fake, gazebo, physical)")
        gw_file.write_text(example.read_text(encoding="utf-8"), encoding="utf-8")
        say(f"  {gw_file.relative_to(ROOT)} örnekten yazıldı (git'e girmez)")
    env = {**read_env(ROOT / ".env"), **read_env(gw_file)}
    extra_env: dict[str, str] = {"GS_GATEWAY": args.gateway}
    host = args.broker or env.get("MQTT_HOST") or ""
    if args.broker:
        extra_env["MQTT_HOST"] = args.broker
    if not host:
        stop(f"broker adresi boş. {gw_file.relative_to(ROOT)} içine MQTT_HOST yaz ya da --broker ADRES ver.")
    port = int(env.get("MQTT_PORT") or 1883)
    say(f"  kaynak: {args.gateway}, broker: {host}:{port}, rover: {env.get('ROVER_ID', '?')}")

    parts = Parts()
    try:
        say("== 2/5 Broker ==")
        if port_open(host, port):
            say("  broker açık")
        elif fake and host in ("127.0.0.1", "localhost"):
            mosq = find_mosquitto()
            if not mosq:
                stop(f"mosquitto yok. Kur: {install_hint('mosquitto')}")
            parts.start("broker", [mosq, "-c", str(ROOT / "ground_station" / "tools" / "mosquitto_dev.conf")], ROOT)
            if not wait_for(lambda: port_open(host, port), 10, parts):
                stop("broker açılmadı.\n" + tail("broker"))
        else:
            stop(f"{host}:{port} broker'ına ulaşılamadı. Rover tarafındaki broker açık mı, ağ (Tailscale) bağlı mı?")

        say("== 3/5 Rover ==")
        if fake:
            rover_args = ["--home", "0,0"]
            if args.sunum:
                rover_args += ["--scenario", "repeated_anomaly", "--time-scale", "2"]
                fake_src = (ROVER / "src" / "rover_mock_gateway" / "fake_rover.py").read_text(encoding="utf-8")
                if '"--rtk"' in fake_src:
                    rover_args += ["--wgs84", "41.0082,28.9784", "--rtk", "fixed"]
            parts.start("rover", ["uv", "run", "--locked", "--python", "3.10", "rover-mock", *rover_args], ROVER)
            if not args.no_camera:
                mtx = shutil.which("mediamtx")
                if mtx and shutil.which("ffmpeg"):
                    if not port_open("127.0.0.1", 8554, 0.5):
                        parts.start("kamera_sunucu", [mtx, str(ROOT / "ground_station" / "video" / "mediamtx.yml")], ROOT)
                        time.sleep(2)
                    parts.start("kamera", ["uv", "run", "--locked", "--python", "3.10", "rover-mock-camera"], ROVER)
                else:
                    say(f"  kamera kapalı (MediaMTX/ffmpeg yok; kurmak için: {install_hint('mediamtx')})")
        else:
            say(f"  rover {args.gateway} tarafında; burada açılmaz")

        say("== 4/5 Backend ==")
        if answers(BACKEND_URL + "/api/health"):
            say("  8000'de bir backend zaten açık: o kullanılıyor (ikinci backend açılmaz).")
            say("  Kaynağı farklıysa önce onu kapat, sonra tekrar çalıştır.")
        else:
            parts.start("backend", ["uv", "run", "--locked", "gs-backend"], BACKEND, extra_env)
            if not wait_for(lambda: answers(BACKEND_URL + "/api/health"), 90, parts):
                stop("backend 90 sn'de açılmadı.\n" + tail("backend"))
            say("  backend hazır")

        say("== 5/5 Ekran ==")
        if answers(SCREEN_URL):
            say("  ekran zaten açık")
        else:
            npm = shutil.which("npm") or "npm"
            if not (FRONTEND / "node_modules").is_dir():
                say("  npm ci (ilk sefer, 1-2 dk)")
                subprocess.run([npm, "ci", "--no-audit", "--no-fund"], cwd=FRONTEND, check=True)
            parts.start("ekran", [npm, "run", "dev", "--", "--host", "127.0.0.1", "--port", "5173", "--strictPort"], FRONTEND)
            if not wait_for(lambda: answers(SCREEN_URL), 60, parts):
                stop("ekran 60 sn'de açılmadı.\n" + tail("ekran"))
        if not args.no_browser:
            webbrowser.open(SCREEN_URL)
        say(f"TAMAM. Ekran: {SCREEN_URL}  Kapatmak için bu pencerede Ctrl+C.")
        if not parts.items:
            return 0
        while True:
            dead = parts.check_alive()
            if dead:
                say(f"UYARI: {dead} kapandı.\n{tail(dead)}")
                return 1
            time.sleep(1)
    except KeyboardInterrupt:
        say("\nKapatılıyor...")
        return 0
    finally:
        parts.stop_all()


if __name__ == "__main__":
    sys.exit(main())
