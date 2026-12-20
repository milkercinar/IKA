#!/usr/bin/env python3
"""TURAN day: every Gazebo rerun the Ground Station still owes, in one command (TESLIM.md H2, H11).

When TURAN (the shared Gazebo machine) is awake and its rover_gateway runs, run this on
the Mac. It only connects to TURAN, the way the screen does. It
never stops, restarts or changes anything on TURAN, and only sends small simulated
commands (0.5 m moves and a 2 m survey, each stopped right after it answers).

From the repository root, with ground_station/gateways/gazebo.env filled in:

    uv run --project ground_station/backend python ground_station/tools/turan_day.py

Steps, each with its own result:
  1. EXP_GCS_007 check   gateway_check.py check (endpoint file, TCP, MQTT login, rover heard)
  2. backend             its OWN backend on port 8010, with GS_GATEWAY=<gateway>, GS_DB=off,
                         its own event log, GS_NO_ANSWER_S=120. Close your usual backend (8000)
                         first: two backends for the same rover share one MQTT client id and
                         keep pushing each other off the broker; the tool stops if 8000 answers.
  3. EXP_GCS_009         answer_time.py: command -> first answer; suggests GS_NO_ANSWER_S (H2)
  4. EXP_GCS_005         gcs_latency.py --label <gateway>: parity and latency (H11)
  5. EXP_GCS_006         gs_e2e_check.py demo + errors (the phases that need nothing stopped) (H11)
EXP_GCS_008 (screen recording of outages) is NOT rerun on Gazebo: it must kill the rover
process, and nothing on TURAN may be stopped. Its Fake Rover result stands.

Results go to workspaces/ground_station/experiments/raw/turan_day_<gateway>_<date>/ and a
short Turkish summary (ozet.md) is printed at the end. With --gateway fake the same run
works on one computer against the Fake Rover (how this tool was tested).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOLS = ROOT / "ground_station" / "tools"
PORT = 8010
NEEDED_CHECKS = ("C1", "C2", "C3", "C4")
MEASURE_NO_ANSWER_S = "120"  # no "yanıt yok" while measuring the real answer time


def tool(name: str, *args: str, env: dict | None = None, timeout: float = 900) -> tuple[int, str]:
    cmd = ["uv", "run", "--project", "ground_station/backend", "python", str(TOOLS / name), *args]
    p = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, timeout=timeout)
    return p.returncode, (p.stdout + p.stderr).strip()


def health(base: str) -> dict | None:
    try:
        with urllib.request.urlopen(base + "/api/health", timeout=2) as r:
            return json.loads(r.read())
    except OSError:
        return None


def rover_heard(base: str) -> bool:
    try:
        with urllib.request.urlopen(base + "/api/rover", timeout=2) as r:
            snap = json.loads(r.read())
    except OSError:
        return False
    return bool((snap.get("pose") or {}).get("local_map"))


def endpoint_problem(gateway: str) -> str | None:
    f = ROOT / "ground_station" / "gateways" / f"{gateway}.env"
    if not f.exists():
        return f"{f.relative_to(ROOT)} yok. Örnekten kopyala: cp {f.relative_to(ROOT)}.example {f.relative_to(ROOT)}"
    values = dict(line.split("=", 1) for line in f.read_text().splitlines() if "=" in line and not line.startswith("#"))
    if gateway != "fake" and not values.get("MQTT_HOST", "").strip():
        return f"{f.relative_to(ROOT)} içinde MQTT_HOST boş (TURAN'ın Tailscale adresi)."
    return None


def last_line(text: str) -> str:
    """Last line of a tool's output that is not a uv/pip warning."""
    lines = [l for l in text.splitlines() if l.strip() and not l.startswith("warning:")]
    return lines[-1] if lines else ""


def phase_checks(path: Path, phase: str) -> str:
    items = [json.loads(l) for l in path.read_text().splitlines() if l.strip()] if path.exists() else []
    items = [i for i in items if i.get("phase") == phase]
    failed = [f"{i['id']} {i['title']}" for i in items if not i.get("ok")]
    text = f"{len(items) - len(failed)}/{len(items)} geçti"
    return text + (f"; kalan: {'; '.join(failed)}" if failed else "")


def last_json(path: Path) -> dict | None:
    if not path.exists():
        return None
    lines = [l for l in path.read_text().splitlines() if l.strip()]
    return json.loads(lines[-1]) if lines else None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--gateway", default="gazebo", help="endpoint file name (gazebo; fake to test)")
    parser.add_argument("--listen", default="60", help="EXP_GCS_005 quiet listening seconds")
    args = parser.parse_args()
    gw = args.gateway
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M")
    out = ROOT / "workspaces" / "ground_station" / "experiments" / "raw" / f"turan_day_{gw}_{stamp}"
    out.mkdir(parents=True, exist_ok=True)
    rows: list[tuple[str, str, str]] = []  # (step, result, detail)

    def say(step: str, ok: bool | None, detail: str) -> None:
        mark = "GEÇTİ" if ok else ("—" if ok is None else "KALDI")
        rows.append((step, mark, detail))
        print(f"== {step}: {mark}  {detail}", flush=True)

    problem = endpoint_problem(gw)
    if problem:
        print(f"DUR: {problem}")
        return 2

    if health("http://127.0.0.1:8000") is not None:
        # Two backends for the same rover use the same MQTT client id and keep pushing each
        # other off the broker (found while testing this tool).
        print("DUR: 8000'de çalışan bir backend var. Önce onun penceresinde Ctrl+C ile kapat, sonra tekrar çalıştır.")
        return 2

    env = {**os.environ, "GS_GATEWAY": gw}
    code, text = tool("gateway_check.py", "check", "--out", str(out / "EXP_GCS_007.jsonl"), env=env, timeout=120)
    (out / "EXP_GCS_007.txt").write_text(text + "\n")
    checks = [json.loads(l) for l in (out / "EXP_GCS_007.jsonl").read_text().splitlines() if l.strip()] \
        if (out / "EXP_GCS_007.jsonl").exists() else []
    failed = [c["id"] for c in checks if not c["ok"]]
    # C1-C4 (endpoint, network, login, rover heard) are needed; video (C5) is not: no Gazebo camera yet.
    needed_ok = len(checks) >= 4 and not [i for i in failed if i in NEEDED_CHECKS]
    say("1 EXP_GCS_007 bağlantı denetimi", needed_ok,
        f"{len(checks) - len(failed)}/{len(checks)} geçti" + (f", kalan: {', '.join(failed)} (video, bu iş için gerekmez)" if failed and needed_ok else ""))
    if not needed_ok:
        print("DUR: Gateway'e bağlanılamadı; TURAN açık mı, rover_gateway çalışıyor mu, Tailscale bağlı mı?")
        return 1

    base = f"http://127.0.0.1:{PORT}"
    benv = {**env, "GS_HTTP_PORT": str(PORT), "GS_DB": "off", "GS_NO_ANSWER_S": MEASURE_NO_ANSWER_S,
            "GS_EVENT_LOG": str(out / "events.jsonl")}
    log = (out / "backend.log").open("w")
    backend = subprocess.Popen(["uv", "run", "--locked", "gs-backend"], cwd=ROOT / "ground_station" / "backend",
                               env=benv, stdout=log, stderr=subprocess.STDOUT)
    try:
        deadline = time.time() + 60
        while time.time() < deadline and not ((health(base) or {}).get("broker_connected") and rover_heard(base)):
            time.sleep(1)
        ok = bool((health(base) or {}).get("broker_connected")) and rover_heard(base)
        say("2 Ayrı backend (port 8010)", ok, "broker bağlı, rover konumu geliyor" if ok else "60 sn'de rover duyulmadı")
        if not ok:
            return 1

        code, text = tool("answer_time.py", "--base", base, "--label", gw, "--out", str(out / "EXP_GCS_009.jsonl"), timeout=900)
        (out / "EXP_GCS_009.txt").write_text(text + "\n")
        r = last_json(out / "EXP_GCS_009.jsonl") or {}
        suggestion = r.get("suggested_gs_no_answer_s")
        say("3 EXP_GCS_009 yanıt süresi (H2)", code == 0,
            f"en yavaş {r.get('slowest_s')} sn, önerilen GS_NO_ANSWER_S={suggestion}")

        code, text = tool("gcs_latency.py", "--base", base, "--label", gw, "--listen", args.listen,
                          "--commands", "10", "--out", str(out / "EXP_GCS_005.json"), timeout=900)
        (out / "EXP_GCS_005.txt").write_text(text + "\n")
        say("4 EXP_GCS_005 eşitlik + gecikme (H11)", code == 0, last_line(text))

        e2e = out / "EXP_GCS_006.jsonl"
        state = out / "e2e_state.json"
        for phase in ("demo", "errors"):
            code, text = tool("gs_e2e_check.py", phase, "--base", base, "--out", str(e2e), "--state", str(state), timeout=600)
            (out / f"EXP_GCS_006_{phase}.txt").write_text(text + "\n")
            say(f"5 EXP_GCS_006 {phase} (H11)", code == 0, phase_checks(e2e, phase))
        tool("gs_e2e_check.py", "report", "--out", str(e2e), "--md", str(out / "EXP_GCS_006.md"), timeout=60)
    finally:
        backend.terminate()
        try:
            backend.wait(timeout=10)
        except subprocess.TimeoutExpired:
            backend.kill()
        log.close()

    lines = [f"# TURAN günü ({gw}), {stamp} UTC", "",
             "Ground Station'ın Gazebo tekrarları (TESLIM H2, H11). TURAN'da hiçbir şey durdurulmadı;",
             "yalnız küçük simülasyon komutları gönderildi. EXP_GCS_008 Gazebo'da bilerek tekrarlanmadı",
             "(rover sürecini öldürmeyi gerektirir). Simülasyon kanıtıdır, güvenlik iddiası değildir.", "",
             "| Adım | Sonuç | Ayrıntı |", "| --- | --- | --- |"]
    lines += [f"| {s} | {m} | {d.replace('|', '/')} |" for s, m, d in rows]
    if suggestion:
        lines += ["", f"Önerilen ayar: `.env` içine `GS_NO_ANSWER_S={suggestion}` (en yavaş yanıtın 2 katı, en az 10)."]
    (out / "ozet.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"\nSonuçlar: {out.relative_to(ROOT)}")
    return 0 if all(m == "GEÇTİ" for _, m, _ in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
