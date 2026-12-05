"""Narrow passage: through the single opening of a gap lane (world rough_terrain v0.11, EXP_NAV_008).

Oğuzhan (2026-12-05, live demo): "önünde bir engel varsa yanından dolanıyor evet, ama iki cismin arasından
geçemiyor. Bunun geliştirilmesi lazım." Each gap lane is a closed corridor with a barrier across it that leaves one
opening of gap_m (hull 0.772 m wide); the start lies west, the goal east of the barrier (offset lanes: sideways in
opposite directions), so the opening is the only route. a) start -> goal through the opening, b) back through it.
The lane comes from IKA_GAP_LANE (default w150). Printed: goal errors (truth), the closest truth gap between the
body and the lane's walls (contact if <= 0). Thresholds per EXP_NAV_008, fixed before its counted runs.
Simulation placeholders only; not a clearance or vehicle capability claim. Not registered in colcon test (a
characterisation course); run by name: IKA_GAP_LANE=w120 scripts/run_sim_acceptance.sh test_sim_terrain_gaps.
"""

import importlib.util
import os

from ament_index_python.packages import get_package_share_directory
import pytest
import yaml

_SPEC = importlib.util.spec_from_file_location(
    "lane_course", os.path.join(os.path.dirname(os.path.abspath(__file__)), "lane_course.py"))
lane_course = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(lane_course)

LANE_ID = os.environ.get("IKA_GAP_LANE", "w150")
_MANIFEST = yaml.safe_load(open(os.path.join(get_package_share_directory("rover_simulation"), "config",
                                             "rough_terrain_manifest.yaml"), encoding="utf-8"))
_GAP = next(s for s in _MANIFEST["structures"] if s["id"] == f"gap_{LANE_ID}")

LANE = {"start": f"gap_{LANE_ID}", "start_pose": [_GAP["start"][0], _GAP["start"][1], 0.0, 0.0],
        "goal_xy": _GAP["goal"], "return": True, "patch_kinds": (), "tag": f"EXP_NAV_008 {LANE_ID}",
        "max_goal_error_m": 0.6, "max_false_lethal_share": None, "wall_lane": LANE_ID, "max_wall_contacts": 0}

generate_test_description, TestLane, TestShutdown = lane_course.make(LANE)
generate_test_description = pytest.mark.launch_test(generate_test_description)
