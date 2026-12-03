"""Low grass: through a dense low grass lane with rigid stakes hidden in it and back (EXP_VEG_002).

Oğuzhan (2026-12-03): "bir yere kadar ot varsa mesela 10 cm falan üzerinden geçebilsin ya da bir ayarı olsun".
World rough_terrain v0.8, start `low_grass_field` 3 m west of a 14 x 6 m walled lane of visual-only grass
(0.05-0.12 m, 10 tufts/m2, no collision: the LiDAR sees it, the tracks pass) with three rigid stakes
(radius 0.015-0.03 m, 0.4-0.8 m, collision) inside. The only way to the goal is through the grass.
Below the negotiable height (map obstacle band and scan slice start 0.15 m above the ground, simulation
placeholder) grass is ground: a) and b) SUCCEEDED within 0.6 m (truth), at most 5 % of the grass cells
lethal, the body never touches a stake. Thresholds fixed in EXP_VEG_002 before its counted runs.
Grass may hide an indication: no-indication ground under grass is never safe, cleared or mine-free.
"""

import importlib.util
import os

import pytest

_SPEC = importlib.util.spec_from_file_location(
    "lane_course", os.path.join(os.path.dirname(os.path.abspath(__file__)), "lane_course.py"))
lane_course = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(lane_course)

LANE = {"start": "low_grass_field", "goal": "low_grass_field_goal", "patch_kinds": ("low_grass",),
        "tag": "EXP_VEG_002", "max_goal_error_m": 0.6, "max_false_lethal_share": 0.05,
        "stake_kind": "stake", "max_stake_contacts": 0}

generate_test_description, TestLane, TestShutdown = lane_course.make(LANE)
generate_test_description = pytest.mark.launch_test(generate_test_description)
