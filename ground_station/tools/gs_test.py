#!/usr/bin/env python3
"""Run every Ground Station check with one command, the same way on macOS, Linux and Windows.

Standard library only. From the repository root:

    uv run --no-project python ground_station/tools/gs_test.py            # everything
    uv run --no-project python ground_station/tools/gs_test.py --quick    # skip the frontend build

Steps (each runs even if an earlier one failed; the summary lists them all):
  interfaces validators   person history, team workflow, schema examples, ROS/MQTT contract,
                          repository, hardware state
  Fake Rover tests        ros2_ws/src/rover_mock/standalone: pytest
  backend tests           ground_station/backend: pytest (MQTT tests need a broker on
                          127.0.0.1:1883, else they are skipped: the summary says so)
  frontend tests + build  ground_station/frontend: vitest, then tsc + vite build
Output of each step goes to logs/gs_test/<step>.log. Exit code 0 only if every step passed.
"""
from __future__ import annotations

import argparse
import os
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOGS = ROOT / "logs" / "gs_test"
UVX = ["uv", "run", "--no-project", "--quiet", "--with", "pyyaml", "--with", "jsonschema", "python"]


def steps(quick: bool) -> list[tuple[str, list[str], Path, dict[str, str]]]:
    npm = shutil.which("npm") or "npm"
    npx = shutil.which("npx") or "npx"
    out: list[tuple[str, list[str], Path, dict[str, str]]] = []
    for name in ("person_history", "team_workflow", "examples", "ros_contract", "repository", "hardware_state"):
        script = ROOT / "interfaces" / "tests" / f"validate_{name}.py"
        if script.is_file():
            out.append((f"denetim_{name}", [*UVX, str(script)], ROOT, {}))
    out.append(("fake_rover", ["uv", "run", "--locked", "--python", "3.10", "pytest", "-q"],
                ROOT / "ros2_ws" / "src" / "rover_mock" / "standalone", {}))
    out.append(("backend", ["uv", "run", "--locked", "pytest", "-q"], ROOT / "ground_station" / "backend",
                {"PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"}))
    out.append(("ekran_test", [npx, "vitest", "run"], ROOT / "ground_station" / "frontend", {}))
    if not quick:
        out.append(("ekran_build", [npm, "run", "build"], ROOT / "ground_station" / "frontend", {}))
    return out


def last_line(text: str) -> str:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    for line in reversed(lines):
        if any(word in line for word in ("passed", "failed", "Tests ", "OK", "built in", "error")):
            return line[:110]
    return lines[-1][:110] if lines else ""


def main() -> int:
    parser = argparse.ArgumentParser(description="TURAN Ground: tüm testler tek komutla (Mac, Linux, Windows)")
    parser.add_argument("--quick", action="store_true", help="ekran build adımını atla")
    args = parser.parse_args()
    for tool in ("uv", "npm"):
        if not shutil.which(tool):
            print(f"DUR: {tool} yok (kurulum: ground_station/KULLANIM_KILAVUZU.md)")
            return 1
    frontend = ROOT / "ground_station" / "frontend"
    if not (frontend / "node_modules").is_dir():
        print("npm ci (ilk sefer, 1-2 dk)", flush=True)
        subprocess.run([shutil.which("npm") or "npm", "ci", "--no-audit", "--no-fund"], cwd=frontend, check=True)
    try:
        with socket.create_connection(("127.0.0.1", 1883), timeout=1):
            broker = True
    except OSError:
        broker = False
    print(f"Sistem: {sys.platform}, broker 127.0.0.1:1883 {'açık' if broker else 'kapalı (MQTT testleri atlanır)'}", flush=True)

    LOGS.mkdir(parents=True, exist_ok=True)
    results: list[tuple[str, bool, str, float]] = []
    for name, cmd, cwd, env in steps(args.quick):
        print(f"== {name} ...", end=" ", flush=True)
        started = time.time()
        proc = subprocess.run(cmd, cwd=cwd, env={**os.environ, **env}, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        text = proc.stdout.decode("utf-8", errors="replace")
        (LOGS / f"{name}.log").write_text(text, encoding="utf-8")
        ok = proc.returncode == 0
        summary = last_line(text)
        results.append((name, ok, summary, time.time() - started))
        print(("GEÇTİ" if ok else "KALDI") + f"  {summary}", flush=True)

    print("\n== Özet ==")
    for name, ok, summary, seconds in results:
        print(f"{'GEÇTİ' if ok else 'KALDI':6} {name:28} {seconds:5.0f} sn  {summary}")
    failed = [name for name, ok, _, _ in results if not ok]
    if failed:
        print(f"\n{len(failed)} adım kaldı: {', '.join(failed)}. Ayrıntı: logs/gs_test/<adım>.log")
        return 1
    print(f"\nTAMAM: {len(results)} adımın hepsi geçti.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
