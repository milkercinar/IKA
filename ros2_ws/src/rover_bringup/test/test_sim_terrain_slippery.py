"""MVP R18.5 Z4: across a low-friction lane and back (EXP_ROBUST_005).

World rough_terrain v0.6, start `slippery_field` 3 m west of a 14 x 6 m slab 2 cm high with friction
mu 0.3 (mud / wet grass placeholder; the rest of the world 1.0). Thresholds fixed before the first run
(2026-11-30): a) to the lane end and b) back: SUCCEEDED within 0.6 m of the goal (truth); at the lane end
at most 5 % of the observed traversability cells on the slab are lethal (it is flat).
Simulation placeholders only; not a traction or terrain capability claim.
"""

import importlib.util
import os

import pytest

_SPEC = importlib.util.spec_from_file_location(
    "lane_course", os.path.join(os.path.dirname(os.path.abspath(__file__)), "lane_course.py"))
lane_course = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(lane_course)

LANE = {"start": "slippery_field", "goal": "slippery_field_goal", "patch_kinds": ("slippery",),
        "tag": "EXP_ROBUST_005", "max_goal_error_m": 0.6, "max_false_lethal_share": 0.05}

generate_test_description, TestLane, TestShutdown = lane_course.make(LANE)
generate_test_description = pytest.mark.launch_test(generate_test_description)
