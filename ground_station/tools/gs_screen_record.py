#!/usr/bin/env python3
"""Screen recording of the disconnect tests with the Fake Rover (W13/W14, EXP_GCS_008).

deadlines.pdf Ground W13: "Bağlantı kopması ve operatör görünürlüğü testlerinin ekran
kaydını sakla." This tool makes that recording on one computer, the same way every
time, and checks on the screen itself (not only in the API) that the operator can
see each outage and each recovery.

It starts its OWN copies of everything on free ports, next to whatever you already
run (your 1883 / 8000 / 5173 stay untouched):

    mosquitto  ->  Fake Rover  ->  backend (GS_GATEWAY=fake-record)  ->  Vite screen  ->  browser

and then plays these steps, with a caption on the screen for each one:

    S0  Hazırlık          screen up, source label "KAYNAK: FAKE", rover heard
    S1  Görev             a navigate mission is sent (HTTP API, like the button)
    S2  Rover kapandı     the Fake Rover process is killed (sudden loss)
    S3  Rover geri        the Fake Rover is started again; it forgot the mission, so the
                          screen must stop showing it as active (H1)
    S4  Broker kapandı    mosquitto is killed; a command is refused (503)
    S5  Broker geri       mosquitto is started again on the same port
    S6  Backend kapandı   the backend is killed; the screen says so itself
    S7  Backend geri      the backend is started again on the same port; it still knows the
                          mission from its database, still not as active (H3, S7b)
    S8  Kayıt             the event log is saved as CSV with its source column

Output folder (--out-dir): kayit.mp4 (H.264, plays in QuickTime), one PNG per step,
results.jsonl (checks), olay_kaydi.csv (backend events with "source"), and
frames/ is removed after the video is made (kept if ffmpeg is missing).

    uv run --project ground_station/backend --locked --with playwright==1.65.3 \
        python ground_station/tools/gs_screen_record.py --out-dir ~/Desktop/TURAN_Ground_teslim/kayit

Browser: Google Chrome if installed (--channel chrome, the Mac default), else the
Playwright Chromium (--browser-path to point at one). ffmpeg makes the mp4.
Simulation evidence only (Fake Rover); no safety claim.
Exit code 0 = all checks passed, 1 = a check failed, 2 = could not run.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from gs_backend.config import find_repo_root

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gateway_check import find_program, free_port, port_open  # noqa: E402  (same folder)
from gs_e2e_check import Api, Run, wait_for  # noqa: E402

# ---- thresholds, fixed before the runs (EXP_GCS_008, 2026-12-03) ----
SCREEN_UP_S = 40.0        # Vite + first page load
ROVER_SEEN_S = 45.0       # first rover data + source label on the screen (first run also installs the Fake Rover)
SILENT_SEEN_S = 16.0      # rover killed -> "veri gelmiyor" on the screen (backend says it after 10 s)
ROVER_BACK_S = 25.0       # rover restarted -> "yeniden geliyor" on the screen
ORPHAN_SEEN_S = 12.0      # H1: restarted rover idle -> old mission no longer active on the screen (backend: 5 s idle)
BROKER_DOWN_SEEN_S = 6.0  # broker killed -> top bar "Broker" red
BROKER_BACK_S = 20.0      # broker restarted -> top bar green again (reconnect is <= ~10 s)
BACKEND_DOWN_SEEN_S = 6.0  # backend killed -> top bar "Backend" red (screen retries every 2 s)
BACKEND_BACK_S = 30.0     # backend restarted -> screen connected again
AFTER_S = 5.0             # each step stays on the video this long after it was seen
FPS = 4                   # screenshots per second while waiting (the video is made from them)
VIEW = {"width": 1440, "height": 900}

PHASE = "rec"
CAPTION_JS = """
([title, sub, stamp]) => {
  let box = document.getElementById("ika-rec-caption");
  if (!box) {
    box = document.createElement("div");
    box.id = "ika-rec-caption";
    box.style.cssText = "position:fixed;left:50%;bottom:18px;transform:translateX(-50%);z-index:99999;" +
      "background:rgba(6,16,28,.92);color:#f2f7fb;border:1px solid #8fd3ff;border-radius:10px;" +
      "padding:10px 18px;font:600 18px/1.35 system-ui,sans-serif;max-width:80vw;text-align:center;" +
      "box-shadow:0 6px 24px rgba(0,0,0,.5);pointer-events:none";
    document.body.appendChild(box);
    const tag = document.createElement("div");
    tag.id = "ika-rec-stamp";
    tag.style.cssText = "position:fixed;right:12px;bottom:12px;z-index:99999;color:#8fd3ff;" +
      "font:12px/1.2 ui-monospace,Menlo,monospace;background:rgba(6,16,28,.8);padding:4px 8px;border-radius:6px;pointer-events:none";
    document.body.appendChild(tag);
  }
  box.innerHTML = "";
  const t = document.createElement("div"); t.textContent = title; box.appendChild(t);
  const s = document.createElement("div"); s.textContent = sub;
  s.style.cssText = "font-weight:400;font-size:14px;color:#9fb7cc;margin-top:2px"; box.appendChild(s);
  document.getElementById("ika-rec-stamp").textContent = stamp;
}
"""


class Stack:
    """Every process of the recording; each one can be killed and started again."""

    def __init__(self, root: Path, rover_id: str, mosquitto: str):
        self.root, self.rover_id, self.mosquitto = root, rover_id, mosquitto
        self.tmp = Path(tempfile.mkdtemp(prefix="ika_rec_"))
        self.broker_port, self.backend_port, self.ui_port = free_port(), free_port(), free_port()
        self.procs: dict[str, subprocess.Popen] = {}
        self.gateway = "fake-record"
        self.gateway_path = root / "ground_station/gateways" / f"{self.gateway}.env"

    def _start(self, name: str, cmd: list[str], cwd: Path, env: dict | None = None) -> None:
        log = (self.tmp / f"{name}.log").open("a")
        # Own process group, so a kill also stops the children (uv -> python, npx -> node).
        self.procs[name] = subprocess.Popen(cmd, cwd=cwd, env=env or os.environ.copy(), stdout=log,
                                            stderr=subprocess.STDOUT, start_new_session=True)

    def kill(self, name: str, sig: int = signal.SIGKILL) -> None:
        proc = self.procs.pop(name, None)
        if proc is None or proc.poll() is not None:
            return
        try:
            os.killpg(proc.pid, sig)
        except ProcessLookupError:
            return
        try:
            proc.wait(10)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()

    def broker(self) -> bool:
        conf = self.tmp / "mosquitto.conf"
        conf.write_text(f"listener {self.broker_port} 127.0.0.1\nallow_anonymous true\n")
        self._start("broker", [self.mosquitto, "-c", str(conf)], self.tmp)
        return wait_for(lambda: port_open(self.broker_port), 6.0)[0]

    def rover(self) -> None:
        env = {**os.environ, "ROVER_ID": self.rover_id, "ROVER_MODE": "fake", "MQTT_HOST": "127.0.0.1",
               "MQTT_PORT": str(self.broker_port), "MQTT_USERNAME": "", "MQTT_PASSWORD": ""}
        cmd = ["uv", "run", "--project", str(self.root / "ros2_ws/src/rover_mock/standalone"), "--locked", "--quiet",
               "rover-mock", "--home", "0,0"]
        self._start("rover", cmd, self.root, env)

    def backend(self) -> None:
        if not self.gateway_path.exists():
            self.gateway_path.write_text(
                "# temporary, made by gs_screen_record.py; removed at the end\n"
                f"MQTT_HOST=127.0.0.1\nMQTT_PORT={self.broker_port}\nVIDEO_TRANSPORT=TBD\n")
        env = {k: v for k, v in os.environ.items() if not k.startswith(("MQTT_", "GS_", "VIDEO_"))}
        env.update({"GS_GATEWAY": self.gateway, "GS_HTTP_PORT": str(self.backend_port), "ROVER_ID": self.rover_id,
                    "GS_EVENT_LOG": str(self.tmp / "events.jsonl"),
                    # Own mission database, so the recording never mixes into the operator's history.
                    "GS_DB": str(self.tmp / "missions.sqlite3")})
        self._start("backend", [sys.executable, "-c", "from gs_backend.main import run; run()"], self.root, env)

    def screen(self) -> None:
        env = {**os.environ, "GS_BACKEND": f"127.0.0.1:{self.backend_port}"}
        npx = shutil.which("npx") or "npx"
        self._start("screen", [npx, "vite", "--port", str(self.ui_port), "--strictPort"],
                    self.root / "ground_station/frontend", env)

    def stop(self) -> None:
        for name in ("screen", "backend", "rover", "broker"):
            self.kill(name, signal.SIGTERM)
        self.gateway_path.unlink(missing_ok=True)

    def log_tail(self, name: str, n: int = 6) -> str:
        path = self.tmp / f"{name}.log"
        lines = path.read_text(errors="replace").splitlines()[-n:] if path.exists() else []
        return " / ".join(line.strip() for line in lines)


class Recorder:
    """Screenshots at FPS while waiting; makes the mp4 at the end."""

    def __init__(self, page, folder: Path):
        self.page, self.folder = page, folder
        self.frames = folder / "frames"
        self.frames.mkdir(parents=True, exist_ok=True)
        self.shots: list[tuple[Path, float]] = []
        self.t0 = time.monotonic()
        self.step = ""

    def caption(self, title: str, sub: str) -> None:
        self.step = title
        stamp = f"EXP_GCS_008 · Fake Rover · {time.strftime('%Y-%m-%d %H:%M:%S')}"
        try:
            self.page.evaluate(CAPTION_JS, [title, sub, stamp])
        except Exception:
            pass  # e.g. during a reload; the next frame tries again

    def shot(self) -> None:
        path = self.frames / f"{len(self.shots):05d}.jpg"
        try:
            self.page.screenshot(path=str(path), type="jpeg", quality=80)
        except Exception:
            return
        self.shots.append((path, time.monotonic()))

    def hold(self, seconds: float, until=None) -> tuple[bool, float]:
        """Records for `seconds`, or until `until()` is true (then stops early). Returns (met, waited)."""
        start = time.monotonic()
        while True:
            self.shot()
            if until is not None:
                try:
                    if until():
                        return True, time.monotonic() - start
                except Exception:
                    pass
            if time.monotonic() - start >= seconds:
                return until is None, time.monotonic() - start
            time.sleep(max(0.0, 1.0 / FPS - 0.05))

    def keep(self, name: str) -> Path:
        path = self.folder / f"{name}.png"
        self.page.screenshot(path=str(path))
        return path

    def video(self, ffmpeg: str | None) -> str:
        if not self.shots:
            return "kare yok"
        if not ffmpeg:
            return f"ffmpeg yok; {len(self.shots)} kare {self.frames} içinde"
        lst = self.folder / "frames.txt"
        lines = []
        for i, (path, t) in enumerate(self.shots):
            nxt = self.shots[i + 1][1] if i + 1 < len(self.shots) else t + 1.0 / FPS
            lines.append(f"file '{path.as_posix()}'\nduration {max(0.05, nxt - t):.3f}\n")
        lines.append(f"file '{self.shots[-1][0].as_posix()}'\n")
        lst.write_text("".join(lines))
        out = self.folder / "kayit.mp4"
        cmd = [ffmpeg, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
               "-vf", "fps=10,scale=trunc(iw/2)*2:trunc(ih/2)*2", "-c:v", "libx264", "-pix_fmt", "yuv420p",
               "-movflags", "+faststart", str(out)]
        done = subprocess.run(cmd, capture_output=True, text=True)
        if done.returncode != 0 or not out.exists():
            return f"ffmpeg hata: {done.stderr.strip()[-300:]}"
        shutil.rmtree(self.frames, ignore_errors=True)
        lst.unlink(missing_ok=True)
        return f"kayit.mp4 ({out.stat().st_size / 1e6:.1f} MB, {self.shots[-1][1] - self.shots[0][1]:.0f} sn)"


# ---- what the screen shows (read from the page itself) -----------------------------


def link_state(page, label: str) -> str:
    """'up' / 'down' / 'unknown' of a top-bar link ("Backend" or "Broker"), '' if not found."""
    return page.evaluate(
        """(label) => {
          for (const el of document.querySelectorAll('.topbar .link')) {
            if (el.textContent.trim().startsWith(label)) {
              return ['up', 'down', 'unknown'].find((c) => el.classList.contains(c)) || '';
            }
          }
          return '';
        }""",
        label,
    )


def source_tag(page) -> str:
    return page.evaluate("() => document.querySelector('.topbar [data-source]')?.dataset.source || ''")


def screen_text(page) -> str:
    return page.evaluate("() => document.body.innerText")


def events_csv(api: Api, path: Path) -> list[dict]:
    events = api.get("/api/events?limit=500") or []
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["time", "source", "level", "category", "kind", "mission_id", "text"])
        for e in events:
            w.writerow([e.get("time"), e.get("source", ""), e.get("level"), e.get("category"), e.get("kind"),
                        e.get("mission_id", ""), e.get("text")])
    return events


def launch(pw, channel: str | None, browser_path: str | None):
    if browser_path:
        return pw.chromium.launch(executable_path=browser_path, headless=True)
    if channel:
        try:
            return pw.chromium.launch(channel=channel, headless=True)
        except Exception as exc:
            print(f"  not: {channel} açılamadı ({str(exc).splitlines()[0]}); Playwright Chromium deneniyor", flush=True)
    return pw.chromium.launch(headless=True)


def record(args) -> int:
    from playwright.sync_api import sync_playwright

    root = find_repo_root()
    mosquitto = find_program("mosquitto")
    if not mosquitto:
        print("DUR: mosquitto bulunamadı (Mac: brew install mosquitto)")
        return 2
    ffmpeg = shutil.which("ffmpeg")
    out_dir = args.out_dir.expanduser()
    out_dir.mkdir(parents=True, exist_ok=True)
    results = out_dir / "results.jsonl"
    results.unlink(missing_ok=True)
    run = Run(PHASE, results)
    stack = Stack(root, args.rover_id, mosquitto)
    api = Api(f"http://127.0.0.1:{stack.backend_port}")
    ui = f"http://127.0.0.1:{stack.ui_port}/"
    print(f"== EXP_GCS_008 ekran kaydı: broker {stack.broker_port}, backend {stack.backend_port}, ekran {stack.ui_port}", flush=True)
    try:
        if not stack.broker():
            print("DUR: mosquitto açılmadı: " + stack.log_tail("broker"))
            return 2
        stack.rover()
        stack.backend()
        stack.screen()
        if not wait_for(lambda: port_open(stack.ui_port) and api.call("GET", "/api/health")[0] == 200, SCREEN_UP_S)[0]:
            print("DUR: ekran/backend açılmadı: " + stack.log_tail("screen") + " | " + stack.log_tail("backend"))
            return 2
        with sync_playwright() as pw:
            browser = launch(pw, args.channel, args.browser_path)
            page = browser.new_context(viewport=VIEW, device_scale_factor=1, locale="tr-TR").new_page()
            try:
                page.add_init_script("try { localStorage.setItem('gs.tab', 'ops'); } catch (e) {}")
            except Exception:
                pass
            page.goto(ui, wait_until="domcontentloaded")
            rec = Recorder(page, out_dir)

            # S0
            rec.caption("S0 · Hazırlık", "Fake Rover, broker, backend ve ekran açık. Kaynak etiketi FAKE olmalı.")
            ok, waited = rec.hold(ROVER_SEEN_S, lambda: api.topic("telemetry_status") is not None
                                  and source_tag(page) == "fake" and args.rover_id in screen_text(page)
                                  and link_state(page, "Broker") == "up")
            run.check("S0", "Rover verisi geldi, broker bağlı, ekranda 'KAYNAK: FAKE' etiketi", ok,
                      f"{waited:.1f} sn, etiket {source_tag(page) or '-'}")
            rec.hold(AFTER_S)
            rec.keep("S0_hazirlik")

            # S1
            rec.caption("S1 · Görev gönderildi", "Hedefe git (6, 4). Rover yürürken bağlantılar tek tek kesilecek.")
            code, body = api.call("POST", "/api/missions/navigate",
                                  {"coordinate_system": "local_map", "target": {"x_m": 6, "y_m": 4, "yaw_rad": 0}})
            mid = body.get("mission_id") if isinstance(body, dict) else None
            ok, waited = rec.hold(10.0, lambda: (api.mission(mid) or {}).get("state") in ("running", "accepted", "completed"))
            run.check("S1", "Görev rovera ulaştı ve ekranda görünüyor", code == 202 and ok,
                      f"HTTP {code}, durum {(api.mission(mid) or {}).get('state', '-') if mid else '-'}")
            rec.hold(AFTER_S)
            rec.keep("S1_gorev")

            # S2
            rec.caption("S2 · Rover kapandı", "Fake Rover süreci aniden öldürüldü. Ekran 10 sn sessizliği yazmalı.")
            stack.kill("rover")
            ok, waited = rec.hold(SILENT_SEEN_S, lambda: "veri gelmiyor" in screen_text(page))
            run.check("S2", "Rover sessizliği ekranda (olay kaydı) görünüyor", ok, f"{waited:.1f} sn")
            rec.hold(AFTER_S)
            rec.keep("S2_rover_kapandi")

            # S3
            rec.caption("S3 · Rover geri", "Fake Rover yeniden başlatıldı. Ekran veri geldiğini yazmalı.")
            stack.rover()
            ok, waited = rec.hold(ROVER_BACK_S, lambda: "yeniden geliyor" in screen_text(page))
            run.check("S3", "Rover dönüşü ekranda görünüyor", ok, f"{waited:.1f} sn")
            # H1 (found in the first EXP_GCS_008 run): the restarted rover forgot the mission.
            ok, waited = rec.hold(ORPHAN_SEEN_S, lambda: "Aktif görev yok" in screen_text(page)
                                  and (api.mission(mid) or {}).get("orphaned_after_s") is not None)
            run.check("S3b", "Unutulan görev ekranda artık aktif değil (H1)", ok, f"{waited:.1f} sn")
            rec.hold(AFTER_S)
            rec.keep("S3_rover_geri")

            # S4
            rec.caption("S4 · Broker kapandı", "mosquitto öldürüldü. Üst çubukta Broker kırmızı olmalı; komut reddedilir.")
            stack.kill("broker")
            ok, waited = rec.hold(BROKER_DOWN_SEEN_S, lambda: link_state(page, "Broker") == "down")
            run.check("S4a", "Üst çubukta Broker kırmızı", ok, f"{waited:.1f} sn")
            code, body = api.call("POST", "/api/missions/return_home", {})
            run.check("S4b", "Broker yokken komut bekletilmeden reddedildi (503)",
                      code == 503 and api.error_code(body) == "BROKER_DISCONNECTED", f"HTTP {code} {api.error_code(body)}")
            rec.hold(AFTER_S)
            rec.keep("S4_broker_kapandi")

            # S5
            rec.caption("S5 · Broker geri", "mosquitto aynı portta yeniden açıldı. Bağlantı kendiliğinden dönmeli.")
            stack.broker()
            ok, waited = rec.hold(BROKER_BACK_S, lambda: link_state(page, "Broker") == "up")
            run.check("S5", "Broker kendiliğinden geri geldi, üst çubuk yeşil", ok, f"{waited:.1f} sn")
            rec.hold(AFTER_S)
            rec.keep("S5_broker_geri")

            # S6
            rec.caption("S6 · Backend kapandı", "Backend süreci öldürüldü. Ekran bunu kendisi söylemeli; broker durumu '?' olur.")
            stack.kill("backend")
            ok, waited = rec.hold(BACKEND_DOWN_SEEN_S, lambda: link_state(page, "Backend") == "down"
                                  and link_state(page, "Broker") == "unknown")
            run.check("S6", "Üst çubukta Backend kırmızı, Broker bilinmiyor (?)", ok, f"{waited:.1f} sn")
            rec.hold(AFTER_S)
            rec.keep("S6_backend_kapandi")

            # S7
            rec.caption("S7 · Backend geri", "Backend aynı portta yeniden açıldı. Ekran yeniden bağlanıp listeyi yenilemeli.")
            stack.backend()
            ok, waited = rec.hold(BACKEND_BACK_S, lambda: link_state(page, "Backend") == "up"
                                  and link_state(page, "Broker") == "up" and source_tag(page) == "fake")
            run.check("S7", "Ekran backend'e yeniden bağlandı, kaynak yine FAKE", ok, f"{waited:.1f} sn")
            # GS-MISSION-DB-001 (H3): the restarted backend still knows the mission, and still not as active.
            back = api.mission(mid) or {}
            run.check("S7b", "Yeniden açılan backend görevi veritabanından hatırlıyor, aktif saymıyor (H3)",
                      bool(back) and back.get("orphaned_after_s") is not None and "Aktif görev yok" in screen_text(page),
                      f"görev {'var' if back else 'yok'}, durum {back.get('state', '-')}")
            rec.hold(AFTER_S)
            rec.keep("S7_backend_geri")

            # S8
            rec.caption("S8 · Kayıt", "Olay kaydı kaynak sütunuyla CSV olarak saklandı. Kayıt bitti.")
            events = events_csv(api, out_dir / "olay_kaydi.csv")
            sources = sorted({e.get("source", "") for e in events})
            run.check("S8", "Olay kaydındaki her satırda kaynak 'fake'", bool(events) and sources == ["fake"],
                      f"{len(events)} olay, kaynaklar {', '.join(sources) or '-'}")
            rec.hold(AFTER_S)
            rec.keep("S8_kayit")
            browser.close()
        made = rec.video(ffmpeg)
        print(f"  video: {made}", flush=True)
    finally:
        stack.stop()
        shutil.rmtree(stack.tmp, ignore_errors=True)
    ok = sum(i["ok"] for i in run.items)
    print(f"Toplam: {ok}/{len(run.items)} geçti · klasör {out_dir}")
    return 0 if run.passed() else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out-dir", type=Path, required=True, help="video, pictures, results and CSV go here")
    parser.add_argument("--rover-id", default="ika-dev-record", help="rover id for the Fake Rover of the recording")
    parser.add_argument("--channel", default="chrome" if sys.platform == "darwin" else None,
                        help="browser channel (Mac default: chrome)")
    parser.add_argument("--browser-path", default=os.environ.get("GS_BROWSER_PATH"),
                        help="a Chromium binary instead of the channel (or GS_BROWSER_PATH)")
    args = parser.parse_args()
    try:
        return record(args)
    except KeyboardInterrupt:
        return 2


if __name__ == "__main__":
    sys.exit(main())
