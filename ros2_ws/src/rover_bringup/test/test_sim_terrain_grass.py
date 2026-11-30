"""MVP R18.4 Z3: into and through a grass lane and back (EXP_ROBUST_004).

World rough_terrain v0.6, start `grass_field` 3 m west of a 14 x 6 m lane of visual-only grass tufts
(0.10-0.40 m, 3 tufts/m2, no collision: the LiDAR sees them, the tracks pass). Behaviour fixed in
EXP_ROBUST_004 after the exploratory runs and before the counted ones (2026-11-30): the rover crosses
and returns, a) and b) SUCCEEDED within 0.6 m of the goal (truth); some of the tallest tufts may be
marked lethal (a single tuft is not told apart from a stake by LiDAR geometry), so lethal shares are
reported only. Grass may hide an indication: no-indication ground under grass is never safe, cleared
or mine-free.
"""

import importlib.util
import os

import pytest

_SPEC = importlib.util.spec_from_file_location(
    "lane_course", os.path.join(os.path.dirname(os.path.abspath(__file__)), "lane_course.py"))
lane_course = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(lane_course)

LANE = {"start": "grass_field", "goal": "grass_field_goal", "patch_kinds": ("grass",),
        "tag": "EXP_ROBUST_004", "max_goal_error_m": 0.6, "max_false_lethal_share": None}

generate_test_description, TestLane, TestShutdown = lane_course.make(LANE)
generate_test_description = pytest.mark.launch_test(generate_test_description)
