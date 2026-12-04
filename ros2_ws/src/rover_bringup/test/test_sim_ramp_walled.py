"""Over a walled ramp (EXP_NAV_006): the only way to the goal is up a 25 deg ramp, across a 3 m platform and down
the same angle; walls close both sides (world rough_terrain v0.12, `walled_ramp`). Oğuzhan (2026-12-04):
"rampadan geçmesini istediğimde durdu arkasını döndü ve işlemi iptal etti". From the platform the far descent is
hidden until the rover is near the edge (EXP_NAV_004).
a) start pocket -> goal pocket, b) back: SUCCEEDED within 0.6 m (truth). Thresholds fixed in EXP_NAV_006 before
its counted runs. Exploration first: not registered in colcon test; run it by name. Simulation placeholders only.
"""

import importlib.util
import os

import pytest

_SPEC = importlib.util.spec_from_file_location(
    "lane_course", os.path.join(os.path.dirname(os.path.abspath(__file__)), "lane_course.py"))
lane_course = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(lane_course)

LANE = {"start": "walled_ramp", "goal": "walled_ramp_goal", "patch_kinds": ("ramp_lane_walled",),
        "tag": "EXP_NAV_006", "max_goal_error_m": 0.6, "max_false_lethal_share": None}

generate_test_description, TestLane, TestShutdown = lane_course.make(LANE)
generate_test_description = pytest.mark.launch_test(generate_test_description)
