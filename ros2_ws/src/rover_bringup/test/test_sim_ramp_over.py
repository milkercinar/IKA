"""Over a ramp: the goal lies beyond the far end of a ramp lane, so the rover must climb, cross the platform and
descend the other side (Oğuzhan, 2026-12-04: "rampadan geçmesini istediğimde durdu arkasını döndü ve işlemi
iptal etti"; EXP_NAV_004).

World rough_terrain, slopes course (P1): each lane rises 1.0 m to a 3 m platform and falls the same angle; lanes
are 5 m wide with open, 1 m high sides. RAMP_DEG (env, default 25) picks the lane. The rover spawns 4 m west of
the lane's foot facing +x; the goal is 3 m east of the lane's far foot, on the lane's centre line shifted by
GOAL_DY (the 25 deg lane's centre line there holds the scatter rock boulder_6: shifted 2.0 m south, 2.1 m from it).
a) SUCCEEDED within 0.6 m (truth). No b). Whether the planner goes over the ramp or around the lane is reported
(largest truth z), not asserted. Exploration test (EXP_NAV_004): not registered in colcon test; run it by name.
Simulation placeholders only; not a terrain capability claim.
"""

import importlib.util
import os

import pytest
from ament_index_python.packages import get_package_share_directory
import yaml

_SPEC = importlib.util.spec_from_file_location(
    "lane_course", os.path.join(os.path.dirname(os.path.abspath(__file__)), "lane_course.py"))
lane_course = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(lane_course)

DEG = int(os.environ.get("RAMP_DEG", "25"))
GOAL_DY = {25: -2.0}.get(DEG, 0.0)
_MANIFEST = yaml.safe_load(open(os.path.join(get_package_share_directory("rover_simulation"), "config",
                                             "rough_terrain_manifest.yaml"), encoding="utf-8"))
_RAMP = next(s for s in _MANIFEST["structures"] if s["kind"] == "ramp_lane" and s["deg"] == DEG)

LANE = {"start": f"ramp_over_{DEG}", "start_pose": [_RAMP["x_up"][0] - 4.0, _RAMP["y"], 0.0, 0.0],
        "goal_xy": [_RAMP["x_down"][1] + 3.0, _RAMP["y"] + GOAL_DY], "return": False, "patch_kinds": ("ramp_lane",),
        "tag": f"EXP_NAV_004_{DEG}", "max_goal_error_m": 0.6, "max_false_lethal_share": None}

generate_test_description, TestLane, TestShutdown = lane_course.make(LANE)
generate_test_description = pytest.mark.launch_test(generate_test_description)
