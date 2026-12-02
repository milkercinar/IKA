"""V2 vegetation: through a tall grass lane with rigid stakes hidden in it and back (EXP_VEG_001).

World rough_terrain v0.7, start `tall_grass_field` 3 m west of a 16 x 6 m lane of visual-only grass
(0.4-1.0 m, 6 tufts/m2, no collision: the LiDAR sees it, the tracks pass) with four rigid stakes
(radius 0.015-0.03 m, 0.4-0.8 m, collision) inside (docs/15_research/VEGETATION_TRAVERSABILITY.md).
Exploratory: today's map treats the grass as an obstacle. Reported per run: goal errors, lethal share of
the grass cells, per stake whether it is lethal and the closest gap between the stake and the body.
Thresholds are written into EXP_VEG_001 before its counted runs. Grass may hide an indication:
no-indication ground under grass is never safe, cleared or mine-free.
"""

import importlib.util
import os

import pytest

_SPEC = importlib.util.spec_from_file_location(
    "lane_course", os.path.join(os.path.dirname(os.path.abspath(__file__)), "lane_course.py"))
lane_course = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(lane_course)

LANE = {"start": "tall_grass_field", "goal": "tall_grass_field_goal", "patch_kinds": ("tall_grass",),
        "tag": "EXP_VEG_001", "max_goal_error_m": 0.6, "max_false_lethal_share": None,
        "stake_kind": "stake", "max_stake_contacts": None}

generate_test_description, TestLane, TestShutdown = lane_course.make(LANE)
generate_test_description = pytest.mark.launch_test(generate_test_description)
