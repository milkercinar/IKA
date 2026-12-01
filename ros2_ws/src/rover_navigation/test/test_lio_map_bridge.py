"""Unit tests for lio_map_bridge.consistent (persistent-correction health gate)."""

import importlib.util
import math
from pathlib import Path

import numpy as np

SPEC = importlib.util.spec_from_file_location(
    "lio_map_bridge", Path(__file__).resolve().parents[1] / "scripts" / "lio_map_bridge.py")
bridge = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bridge)


def pose(x, y, yaw=0.0):
    t = np.eye(4)
    t[:2, :2] = [[math.cos(yaw), -math.sin(yaw)], [math.sin(yaw), math.cos(yaw)]]
    t[:2, 3] = [x, y]
    return t


def test_a_settled_correction_is_consistent():
    """A loop closure: GLIM moves 1.2 m once and stays there (small jitter)."""
    run = [pose(1.2 + 0.01 * k, 0.3, 0.002 * k) for k in range(20)]
    assert bridge.consistent(run, 0.5, 0.17)


def test_a_diverging_glim_is_not_consistent():
    """EXP_TERRAIN_004: the corrections grew 2 m, 31 m, 79 m, ... between accepted ones."""
    run = [pose(2.0 * 1.5 ** k, 0.0) for k in range(20)]
    assert not bridge.consistent(run, 0.5, 0.17)
    spinning = [pose(1.0, 0.0, 0.3 * k) for k in range(20)]
    assert not bridge.consistent(spinning, 0.5, 0.17)


def test_a_return_to_the_correction_before_a_jump_is_recognised():
    """EXP_ROBUST_003 explore 5: a persistent 0.74 m GLIM excursion was accepted, the return was rejected."""
    before = pose(0.0, 0.0, 0.0)
    assert bridge.returning(before, pose(0.1, 0.0, 0.01), 1.0, 0.5, 0.5, 0.5, 0.17)    # back within 0.1 m
    assert not bridge.returning(before, pose(0.0, 0.74, 0.0), 1.0, 0.5, 0.5, 0.5, 0.17)  # still at the jump
    assert not bridge.returning(before, pose(0.1, 0.0, 0.3), 1.0, 0.5, 0.5, 0.5, 0.17)   # turned 0.3 rad
    assert not bridge.returning(before, pose(0.45, 0.0, 0.0), 0.0, 0.2, 0.5, 0.5, 0.17)  # not explained by slip


def test_a_large_correction_needs_distance_driven():
    """Slip/drift grows with distance; GLIM failing while the rover turns in place does not."""
    assert bridge.plausible(0.4, 0.0, 0.5, 0.5)          # small, standing: fine
    assert not bridge.plausible(5.0, 0.3, 0.5, 0.5)      # EXP_TERRAIN_004 hm7: metres while turning in place
    assert bridge.plausible(1.2, 20.0, 0.5, 0.5)         # a loop closure after a 20 m drive


def test_slip_moves_the_correction_but_not_its_yaw():
    """EXP_TERRAIN_004 hm30: downhill track slip kept the needed correction moving; yaw agreed."""
    sliding = [pose(1.4 + 0.04 * k, -0.3, 0.004 * k) for k in range(20)]   # 0.76 m drift, 4 deg
    assert not bridge.consistent(sliding, 0.5, 0.17)                         # translation would reject it
    assert bridge.consistent(sliding, math.inf, 0.17)                        # yaw-only accepts it
    assert bridge.plausible(1.4, 10.0, 0.5, 0.5)                             # 10 m driven downhill
    turning = [pose(1.0, 0.0, 0.3 * k) for k in range(20)]
    assert not bridge.consistent(turning, math.inf, 0.17)                    # a spinning GLIM still fails


def test_odom_anchor_holds_the_odometry_while_the_global_pose_drifts():
    a = bridge.OdomAnchor(gap_s=2.0, reanchor_m=2.0, settle_n=5, settle_m=0.05)
    t = 0.0
    for i in range(5):  # start: follow the global pose until it settles, then anchor
        t += 0.1
        out, _ = a.update(t, pose(0.1 * i, 0.0), pose(0.1 * i, 0.0))
    assert a.anchor is not None
    for i in range(50):  # descent: the global pose drifts 1 m, the odometry holds
        t += 0.1
        truth = pose(0.5 + 0.1 * i, 0.0)
        out, _ = a.update(t, pose(0.5 + 0.1 * i, 0.02 * i), truth)
    assert np.allclose(out, truth)


def test_odom_anchor_follows_the_global_pose_after_a_silence_and_a_runaway():
    a = bridge.OdomAnchor(gap_s=2.0, reanchor_m=2.0, settle_n=5, settle_m=0.05)
    for i in range(5):
        a.update(0.1 * (i + 1), pose(0.0, 0.0), pose(0.0, 0.0))
    assert a.anchor is not None
    # LiDAR outage: the odometry drifted 30 m on the IMU alone, GLIM relocalised its global pose
    out, message = a.update(42.0, pose(1.0, 0.0), pose(31.0, 0.0))
    assert "silence" in message and np.allclose(out, pose(1.0, 0.0))
    for i in range(4):  # with the first one after the silence: settle_n settled alignments
        out, message = a.update(42.1 + 0.1 * i, pose(1.0, 0.0), pose(31.0, 0.0))
    assert "anchored" in message and np.allclose(a.anchor @ pose(31.0, 0.0), pose(1.0, 0.0))
    # odometry runaway: 3 m away from the global pose for settle_n updates -> global pose again
    for i in range(5):
        out, message = a.update(43.0 + 0.1 * i, pose(1.0, 0.0), pose(34.0, 0.0))
    assert "left the global pose" in message and np.allclose(out, pose(1.0, 0.0))


def test_start_anchor_removes_glim_s_initial_yaw():
    glim_first = pose(0.02, -0.01, math.radians(1.7))
    glim_first[:3, :3] = glim_first[:3, :3] @ np.array([[1, 0, 0], [0, math.cos(0.05), -math.sin(0.05)],
                                                         [0, math.sin(0.05), math.cos(0.05)]])  # some roll
    odom_first = pose(0.0, 0.0, 0.0)
    fix = bridge.start_anchor(glim_first, odom_first)
    anchored = fix @ glim_first
    assert abs(bridge.yaw_of(anchored[:3, :3])) < 1e-9 and np.allclose(anchored[:2, 3], 0.0)
    assert np.isclose(anchored[2, 1], glim_first[2, 1])          # roll/pitch (gravity) untouched
    later = fix @ (glim_first @ pose(20.0, 0.0))                 # 20 m straight ahead of the start
    assert np.allclose(later[:2, 3], [20.0, 0.0], atol=0.03)


def test_degeneracy_gate_closes_below_the_threshold_and_reopens_with_hysteresis():
    g = bridge.DegeneracyGate(min_eig=5.0, clear_factor=1.5, clear_n=3)
    assert g.observe(0.0, 40.0) is None and not g.degenerate
    assert g.observe(0.5, 2.0) == "entered" and g.degenerate
    for t, v in ((1.0, 6.0), (1.5, 9.0), (2.0, 4.0), (2.5, 8.0), (3.0, 8.0)):  # 6 < 7.5 and 4 reset the run
        assert g.observe(t, v) is None and g.degenerate
    assert g.observe(3.5, 8.0) == "recovered" and not g.degenerate
    assert g.pop_recovered() and not g.pop_recovered()
    off = bridge.DegeneracyGate(min_eig=0.0)
    assert off.observe(0.0, 0.0) is None and not off.degenerate


def test_slew_moves_by_at_most_the_rate_limit_and_lands_on_the_target():
    current, target = pose(0.0, 0.0, 0.0), pose(0.3, 0.4, 0.1)
    step = bridge.slew(current, target, 0.05, 0.02)
    assert abs(np.linalg.norm(step[:3, 3]) - 0.05) < 1e-9     # translation-bound: f = 0.1 of 0.5 m
    assert abs(bridge.yaw_of(step[:3, :3]) - 0.01) < 1e-9     # same fraction of the 0.1 rad
    for _ in range(100):
        current = bridge.slew(current, target, 0.05, 0.02)
    assert np.allclose(current, target, atol=1e-9)


def test_slew_without_rotation_is_a_translation_clamp():
    step = bridge.slew(pose(1.0, 1.0, 0.5), pose(2.0, 1.0, 0.5), 0.1, 0.02)
    assert np.allclose(step[:2, 3], [1.1, 1.0]) and abs(bridge.yaw_of(step[:3, :3]) - 0.5) < 1e-9


def test_after_degeneracy_glim_is_kept_when_slip_explains_the_difference():
    # 5 m dead reckoned, GLIM 0.6 m from the held pose: slip can explain it (0.5 + 0.5 x 5 = 3 m)
    assert bridge.glim_still_plausible(pose(5.6, 0.0), pose(5.0, 0.0), 5.0, 0.5, 0.5, 0.17)
    # Z6: GLIM stood still at the start while the rover dead-reckoned 10 m -> re-anchor
    assert not bridge.glim_still_plausible(pose(0.2, 0.0), pose(10.0, 0.0), 10.0, 0.5, 0.5, 0.17)
    # yaw disagreement beyond the jump limit -> re-anchor
    assert not bridge.glim_still_plausible(pose(5.0, 0.0, 0.3), pose(5.0, 0.0), 5.0, 0.5, 0.5, 0.17)


def test_turning_in_place_holds_only_after_a_turn_without_driving():
    """EXP_ROBUST_002 diagnosis: GLIM wobbled 0.1-0.2 m with every turn on the summit, EKF and truth still."""
    assert bridge.turning_in_place(1.2, 0.05, 0.5, 0.3)        # spun on the spot
    assert not bridge.turning_in_place(0.2, 0.05, 0.5, 0.3)    # standing, hardly turned: normal gate
    assert not bridge.turning_in_place(1.2, 0.8, 0.5, 0.3)     # turned while driving a curve: normal gate
    assert not bridge.turning_in_place(1.2, 0.05, 0.0, 0.3)    # disabled
