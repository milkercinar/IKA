"""MVP R18.3 Z1 + Z2: across rough soil and gravel and back (EXP_ROBUST_003).

World rough_terrain v0.6, start `rough_field` 3 m west of a 6 m wide lane: 12 m micro-relief soil
(seeded waves, 8.5 cm peak to peak, <= 7.7 deg), a 2 m gap, 10 m of gravel (720 static stones,
2-6 cm), localization features around (lane_course.py). Thresholds fixed before the first run
(2026-11-30): a) to the lane end and b) back: SUCCEEDED within 0.6 m of the goal (truth); at the lane
end at most 5 % of the observed traversability cells inside each patch are lethal (no obstacle or lethal
slope there in truth: bumps <= 7.7 deg, stones <= 6 cm < the 0.15 m obstacle band).
Simulation placeholders only; not a terrain capability or clearance claim.
"""

import importlib.util
import os

import pytest

_SPEC = importlib.util.spec_from_file_location(
    "lane_course", os.path.join(os.path.dirname(os.path.abspath(__file__)), "lane_course.py"))
lane_course = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(lane_course)

LANE = {"start": "rough_field", "goal": "rough_field_goal", "patch_kinds": ("micro_relief", "gravel"),
        "tag": "EXP_ROBUST_003", "max_goal_error_m": 0.6, "max_false_lethal_share": 0.05}

generate_test_description, TestLane, TestShutdown = lane_course.make(LANE)
generate_test_description = pytest.mark.launch_test(generate_test_description)
