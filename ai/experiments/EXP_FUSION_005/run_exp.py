#!/usr/bin/env python3
"""Run EXP_FUSION_005 recordings with the EXP_FUSION_003 orchestrator (host side, repository root).

    python3 ai/experiments/EXP_FUSION_005/run_exp.py [E1 E2 E3]
Output: $IKA_DATA_ROOT/experiments/EXP_FUSION_005/<run>/{detections,colorized}/*.npz (outside Git).
"""

from pathlib import Path
import runpy

if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    runpy.run_path(str(here.parent / "EXP_FUSION_003" / "run_exp.py"), run_name="exp3")["main"](here)
