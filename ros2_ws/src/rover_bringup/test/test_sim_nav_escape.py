"""Escape: the rover starts nose-up against a 0.25 m block and must back out to a goal behind it (EXP_NAV_003).

Oğuzhan (2026-12-03 night): "tank hemen afallayıp hareket edemiyor". Seen in EXP_TERRAIN_008 (slopes run 1)
and its mountain run 7: once the padded footprint touches a lethal cell, every Nav2 move fails at the
current pose (RPP "collision ahead", Spin/BackUp "Collision Ahead"), while rover_vehicle's own map gate
would allow backing out (it checks only the cells the move sweeps outside today's footprint).
World rough_terrain (unchanged), steps lane: the 0.25 m block `step_25` spans x 20-23, y 49.5-52.5. The rover
spawns at (19.05, 51.0) facing it (+x): the hull nose 0.30 m, the front module placeholder 0.10 m from the
face, so the padded footprint (0.1 m) and the step hazard in front of the face overlap. a) to a goal 4 m
behind (15.0, 51.0): SUCCEEDED within 0.6 m (truth). No b): returning nose-up to the block is not the point.
Thresholds fixed in EXP_NAV_003 before its counted runs. Simulation placeholders only.
Known to fail on develop today (EXP_NAV_003 baseline 0/2: the rover never moves), so it is not registered in
colcon test; run it by name: scripts/run_sim_acceptance.sh test_sim_nav_escape.
"""

import importlib.util
import os

import pytest

_SPEC = importlib.util.spec_from_file_location(
    "lane_course", os.path.join(os.path.dirname(os.path.abspath(__file__)), "lane_course.py"))
lane_course = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(lane_course)

LANE = {"start": "nav_escape", "start_pose": [19.05, 51.0, 0.0, 0.0], "goal_xy": [15.0, 51.0],
        "return": False, "patch_kinds": ("step",), "tag": "EXP_NAV_003", "max_goal_error_m": 0.6,
        "max_false_lethal_share": None}

generate_test_description, TestLane, TestShutdown = lane_course.make(LANE)
generate_test_description = pytest.mark.launch_test(generate_test_description)
