"""Ditch lane: across a narrow trench and through a sloped dip on a raised deck, and back (EXP_TERRAIN_009).

Oğuzhan (2026-12-03 night): "Rampaları çıkabildiği kadar çıkarmaya çalış, çukuru da aynı şekilde."
World rough_terrain v0.10, start `ditch_field` 3 m west of a 10 deg access ramp up to a 0.5 m deck (3 m wide).
The deck is cut by a 0.3 m trench down to the ground (the 1.3 m tracks span it) and by a dip with 20 deg walls
down to the ground (1.2 m flat bottom, walled at its sides). The deck ends in a 0.5 m drop beyond the goal and
its sides drop 0.5 m to the ground. v0.10 (EXP_TERRAIN_012): in v0.9 the rover drove around the open deck on the
ground and stopped beside the goal (the 5 m nearest-reachable fallback); walls now enclose the start pocket and
the lane flush with the deck sides and its east end, so the only way to the goal is across the trench and
through the dip. a) to the goal on the far deck and b) back to the start: SUCCEEDED within 0.6 m (truth).
Thresholds fixed in EXP_TERRAIN_009 before its counted runs, unchanged in EXP_TERRAIN_012. Simulation
placeholders, not a vehicle capability claim; the deck and the dip are terrain shapes only, no statement about
what lies in or under them.
"""

import importlib.util
import os

import pytest

_SPEC = importlib.util.spec_from_file_location(
    "lane_course", os.path.join(os.path.dirname(os.path.abspath(__file__)), "lane_course.py"))
lane_course = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(lane_course)

LANE = {"start": "ditch_field", "goal": "ditch_field_goal", "patch_kinds": ("ditch_trench", "ditch_dip"),
        "tag": "EXP_TERRAIN_012", "max_goal_error_m": 0.6, "max_false_lethal_share": None}

generate_test_description, TestLane, TestShutdown = lane_course.make(LANE)
generate_test_description = pytest.mark.launch_test(generate_test_description)
