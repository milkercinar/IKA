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


def lane_drive(seed=1):
    """Truth of an out-and-back 30 m lane at 0.4 m/s and a GLIM lagging along-track while it drives
    (EXP_ROBUST_003: up to ~1 m, recovering when the rover stops), both in map; GNSS in east/north
    rotated 30 deg from map with 0.5 m white noise at 5 Hz."""
    rng = np.random.default_rng(seed)
    t = np.arange(0.0, 200.0, 0.2)
    x = np.interp(t, [0, 15, 90, 100, 175, 200], [0, 0, 30, 30, 0, 0])
    truth = np.stack([x, 0.3 * np.sin(t / 20.0)], axis=1)
    velocity = np.gradient(truth, t, axis=0)
    error = np.zeros_like(truth)  # GLIM - truth: lags while driving, decays at rest, never jumps
    for i in range(1, len(t)):
        moving = np.linalg.norm(velocity[i]) > 0.1
        error[i] = error[i - 1] + (-0.05 * velocity[i] if moving else -0.1 * error[i - 1]) * 0.2
        norm = np.linalg.norm(error[i])
        if norm > 1.2:
            error[i] *= 1.2 / norm  # ~1 m over a 30 m leg, back to ~0.1-0.2 m within ~10 s of rest, as measured
    glim = truth + error
    rot = np.array([[math.cos(-0.52), -math.sin(-0.52)], [math.sin(-0.52), math.cos(-0.52)]])
    en = truth @ rot.T + np.array([12.0, -7.0]) + rng.normal(0.0, 0.5, (len(t), 2))
    return t, truth, glim, en


def test_gnss_anchor_bounds_glim_along_track_drift():
    t, truth, glim, en = lane_drive()
    anchor = bridge.GnssAnchor()
    corrected, raw, aligned_at = [], [], None
    for k in range(len(t)):
        message = anchor.add(t[k], en[k], glim[k])
        if message and aligned_at is None:
            aligned_at = t[k]
        if not anchor.aligned:
            assert np.allclose(anchor.offset, 0.0)           # no geometry, no correction
        elif t[k] > aligned_at + 10.0:
            corrected.append(np.linalg.norm(glim[k] + anchor.offset - truth[k]))
            raw.append(np.linalg.norm(glim[k] - truth[k]))
    assert aligned_at is not None and aligned_at < 60.0
    raw, corrected = np.array(raw), np.array(corrected)
    assert raw.max() > 0.7                                    # the drift the test is about
    assert np.sqrt(np.mean(corrected ** 2)) < min(0.25, np.sqrt(np.mean(raw ** 2)) / 3.0) and corrected.max() < 0.5
    assert abs(math.degrees(anchor.theta) - 30.0) < 2.0      # recovered east/north -> map rotation


def test_gnss_anchor_skips_an_outlier_fix_and_reopens_on_a_lasting_step():
    t, truth, glim, en = lane_drive(seed=2)
    anchor = bridge.GnssAnchor()
    for k in range(600):
        anchor.add(t[k], en[k], glim[k])
    assert anchor.aligned
    before = anchor.offset.copy()
    anchor.add(t[600], en[600] + np.array([25.0, 0.0]), glim[600])   # one multipath spike
    assert np.linalg.norm(anchor.offset - before) < 0.05
    events = [anchor.add(t[k], en[k], glim[k] - np.array([3.0, 0.0])) for k in range(601, 700)]  # GLIM relocalised 3 m off
    assert any(e and "re-opened" in e for e in events)
    assert abs(anchor.offset[0] - 3.0) < 0.6


def test_gnss_anchor_with_the_start_translation_also_bounds_the_lane_drift():
    t, truth, glim, en = lane_drive()
    anchor = bridge.GnssAnchor(start_translation=True)
    corrected, raw = [], []
    for k in range(len(t)):
        anchor.add(t[k], en[k], glim[k])
        if anchor.aligned and t[k] > 70.0:
            corrected.append(np.linalg.norm(glim[k] + anchor.offset - truth[k]))
            raw.append(np.linalg.norm(glim[k] - truth[k]))
    raw, corrected = np.array(raw), np.array(corrected)
    assert anchor.start_n >= 70                               # the 15 s at the start, nothing after it
    assert np.sqrt(np.mean(corrected ** 2)) < min(0.25, np.sqrt(np.mean(raw ** 2)) / 3.0) and corrected.max() < 0.5
    assert abs(math.degrees(anchor.theta) - 30.0) < 2.0


def standing_off_track(seed=4):
    """EXP_NAV_034 c2 in short: 20 s at the start, a 25 m out-and-back leg with GLIM good (B1), a 15 m leg to
    the side on which GLIM's error grows to 0.45 m across the track, then 240 s standing there with that error
    held (the ramp lock); GNSS as in lane_drive."""
    rng = np.random.default_rng(seed)
    t = np.arange(0.0, 440.0, 0.2)
    x = np.interp(t, [0, 20, 70, 120, 150, 440], [0, 0, 25, 0, 0, 0])
    y = np.interp(t, [0, 120, 150, 440], [0, 0, 15, 15])
    truth = np.stack([x, y], axis=1)
    error = np.stack([0.45 * np.clip((t - 120.0) / 30.0, 0.0, 1.0), np.zeros_like(t)], axis=1)
    rot = np.array([[math.cos(-0.52), -math.sin(-0.52)], [math.sin(-0.52), math.cos(-0.52)]])
    en = truth @ rot.T + np.array([12.0, -7.0]) + rng.normal(0.0, 0.5, (len(t), 2))
    return t, truth, truth + error, en


def test_gnss_anchor_start_translation_keeps_correcting_a_rover_that_stands_where_glim_is_off():
    """EXP_LOC_007: refitted to GLIM's positions all mission long, 240 s of standing where GLIM is 0.45 m off
    pull the alignment onto GLIM and the correction there fades; pinned at the start block and frozen after the
    first 40 m of path it stays."""
    t, truth, glim, en = standing_off_track()
    errors, events = {}, []
    for start in (False, True):
        anchor = bridge.GnssAnchor(start_translation=start)
        for k in range(len(t)):
            event = anchor.add(t[k], en[k], glim[k])
            if start and event:
                events.append(event)
        errors[start] = float(np.linalg.norm(glim[-1] + anchor.offset - truth[-1]))
    assert errors[False] > 0.3       # the EXP_NAV_034 c2 signature: 0.41 m held on the ramp
    assert errors[True] < 0.15
    assert any("frozen" in e for e in events) and abs(math.degrees(anchor.theta) - 30.0) < 1.0


def test_gnss_anchor_start_block_survives_a_jittering_fresh_glim():
    """EXP_NAV_060: 10 s at the start with GLIM jittering 2 cm per pose (fresh GLIM), then the standing_off_track
    drive. The start block used to end on the first pair faster than 0.05 m/s (1 cm per 0.2 s): it closed with
    a few fixes and the fit fell back to the whole-mission refit (EXP_NAV_059 c1). It now ends when GLIM has
    left the start position by 0.2 m, and says how many fixes it holds."""
    t, truth, glim, en = standing_off_track()
    rng = np.random.default_rng(7)
    glim = glim + rng.normal(0.0, 0.02, glim.shape)
    anchor = bridge.GnssAnchor(start_translation=True)
    events = [e for e in (anchor.add(t[k], en[k], glim[k]) for k in range(len(t))) if e]
    assert 90 <= anchor.start_n <= 110                        # the 20 s at the start (5 Hz), nothing after it
    assert any(e.startswith("GNSS start block closed after") and "whole-mission" not in e for e in events)
    assert any("frozen" in e for e in events)
    assert float(np.linalg.norm(glim[-1] + anchor.offset - truth[-1])) < 0.15


def test_gnss_anchor_says_when_the_start_block_is_too_short():
    t, truth, glim, en = lane_drive()
    anchor = bridge.GnssAnchor(start_translation=True)
    events = []
    for k in range(len(t)):
        if t[k] < 13.0:
            continue                                          # the rover stood only 2 s before it drove
        e = anchor.add(t[k], en[k], glim[k])
        if e:
            events.append(e)
    assert any("whole-mission fit" in e for e in events)
    assert not any("frozen" in e for e in events)


def test_east_north_of_a_fix():
    e, n = bridge.enu_of(41.0082 + 1e-5, 28.9784 + 1e-5, 41.0082, 28.9784)
    assert abs(n - 1.113) < 0.01 and abs(e - 0.840) < 0.01


def _still(hold, t0, t1, rate=10.0, xy=(1.0, 2.0), yaw=0.3):
    for k in range(int((t1 - t0) * rate) + 1):
        hold.motion(t0 + k / rate, xy, yaw)


def test_gnss_still_hold_keeps_the_applied_offset_through_the_filter_random_walk():
    """EXP_LOC_003: standing still, the applied GNSS offset does not follow the filter's random walk (the tank
    shook 24-27 cm in the 2026-12-07 demo); GLIM's correction is not touched by this hold."""
    hold = bridge.GnssStillHold()
    _still(hold, 0.0, 2.0)
    assert hold.still
    rng = np.random.default_rng(3)
    applied, target = np.array([0.4, -0.2]), np.array([0.4, -0.2])
    seen = []
    for _ in range(600):                                  # 60 s at 10 Hz, ~0.25 m random walk of the filter
        target = target + rng.normal(0.0, 0.015, 2)
        target = np.clip(target, [0.25, -0.35], [0.55, -0.05])
        applied = hold.step(applied, target, 0.2 * 0.1)
        seen.append(applied.copy())
    assert np.allclose(np.array(seen), [0.4, -0.2])


def test_gnss_still_hold_takes_a_real_step_and_follows_when_moving():
    hold = bridge.GnssStillHold()
    _still(hold, 0.0, 2.0)
    applied, target = np.zeros(2), np.array([0.8, 0.0])     # a re-opened filter: 0.8 m step while still
    for _ in range(100):
        applied = hold.step(applied, target, 0.02)
    assert np.linalg.norm(target - applied) <= 0.02 + 1e-9    # caught up at the normal rate to settle_m, no jump
    small = target + np.array([0.0, 0.1])
    assert np.allclose(hold.step(applied, small, 0.02), applied)   # settled: small changes held again
    hold.motion(2.2, (1.5, 2.0), 0.3)                       # 0.5 m in 0.1 s: moving
    assert not hold.still
    moved = hold.step(applied, small, 0.02)
    assert np.isclose(np.linalg.norm(moved - applied), 0.02)       # follows at the normal rate
    off = bridge.GnssStillHold(enabled=False)
    _still(off, 0.0, 2.0)
    assert np.allclose(off.step(np.zeros(2), np.array([0.01, 0.0]), 0.02), [0.01, 0.0])


def test_gnss_still_hold_needs_after_s_of_standing_and_counts_turning_as_motion():
    hold = bridge.GnssStillHold(after_s=1.0)
    _still(hold, 0.0, 0.5)
    assert not hold.still
    _still(hold, 0.6, 1.2)
    assert hold.still
    hold.motion(1.3, (1.0, 2.0), 0.3 + 0.05)               # 0.5 rad/s in place
    assert not hold.still


def test_still_settled_accepts_a_steady_correction_after_standing():
    """EXP_LOC_004: at the 15 deg top a 0.70-0.74 m correction stood steady while the rover stood (map gate
    zeroed its turns); it is accepted after after_s of standing with accept_after steady candidates."""
    steady = [pose(0.70 + 0.002 * (k % 3), -0.05, 0.003) for k in range(20)]
    args = dict(rejections=20, accept_after=20, candidates=steady, jump_m=0.71, jump_rad=0.004,
                spread_m=0.05, max_m=1.0, max_rad=0.17)
    assert bridge.still_settled(3.2, 3.0, **args)
    assert not bridge.still_settled(2.5, 3.0, **args)                # not standing long enough
    assert not bridge.still_settled(5.0, 0.0, **args)                # disabled
    assert not bridge.still_settled(5.0, 3.0, **{**args, "rejections": 12})
    assert not bridge.still_settled(5.0, 3.0, **{**args, "jump_m": 1.4})  # over the cap


def test_still_settled_refuses_a_drifting_or_turning_glim():
    """The mountain GLIM drift (consistent steps) and the turn wobble (0.1-0.2 m) are not steady."""
    drifting = [pose(0.6 + 0.02 * k, 0.0) for k in range(20)]       # 2 cm per update
    wobble = [pose(0.4 + 0.15 * (k % 2), 0.0) for k in range(20)]
    turning = [pose(0.7, 0.0, 0.03 * k) for k in range(20)]
    for run in (drifting, wobble, turning):
        assert not bridge.still_settled(5.0, 3.0, 20, 20, run, 0.7, 0.0, 0.05, 1.0, 0.17)


def test_still_for_counts_seconds_since_the_rover_stopped():
    hold = bridge.GnssStillHold()
    for k in range(10):                      # driving 0.5 m/s
        hold.motion(0.1 * k, (0.05 * k, 0.0), 0.0)
    assert hold.still_for(0.9) == 0.0
    for k in range(10, 50):                  # standing from t = 0.9 s
        hold.motion(0.1 * k, (0.45, 0.0), 0.0)
    assert abs(hold.still_for(4.9) - 4.0) < 1e-6
    hold.motion(5.0, (0.6, 0.0), 0.0)        # moves again
    assert hold.still_for(5.0) == 0.0


class _Recorder:
    def __init__(self):
        self.fixes = []

    def add(self, t, en, antenna, variance=None):
        self.fixes.append((t, tuple(antenna)))
        return None


def _pairing_host():
    from types import SimpleNamespace
    host = SimpleNamespace(gnss=_Recorder(), gnss_pending=[], gnss_pair_wait_s=2.0, glim_history=[],
                           gnss_lever=np.array([0.0, 0.0, 0.0, 1.0]), gnss_last=None,
                           get_logger=lambda: SimpleNamespace(warn=lambda *a, **k: None))
    host.pair_gnss = lambda: bridge.LioMapBridge.pair_gnss(host)
    host.remember_for_gnss = lambda stamp_s, m: bridge.LioMapBridge.remember_for_gnss(host, stamp_s, m)
    return host


def _pose(x):
    m = np.eye(4)
    m[0, 3] = x
    return m


def test_gnss_fix_waits_for_the_lagging_glim_pose():
    """EXP_NAV_060: GLIM's pose for a fix's time is published after the fix arrives; pairing on arrival skipped
    most fixes. Every fix at 5 Hz now pairs with the GLIM pose (10 Hz, 0.3 s lag) at its own time."""
    host = _pairing_host()
    glim_t = np.arange(0.0, 10.0, 0.1)
    fixes = np.arange(1.0, 9.0, 0.2)
    gi = 0
    for ft in fixes:
        while gi < len(glim_t) and glim_t[gi] + 0.3 <= ft:   # poses published 0.3 s after their stamp
            host.glim_history.append((glim_t[gi], _pose(glim_t[gi])))
            host.pair_gnss()
            gi += 1
        host.gnss_pending.append((ft, np.zeros(2), None))
        host.pair_gnss()
    while gi < len(glim_t):
        host.glim_history.append((glim_t[gi], _pose(glim_t[gi])))
        host.pair_gnss()
        gi += 1
    assert len(host.gnss.fixes) == len(fixes)
    assert all(abs(t - a[0]) < 0.06 for t, a in host.gnss.fixes)   # paired with the pose at its own time
    assert [t for t, _ in host.gnss.fixes] == sorted(t for t, _ in host.gnss.fixes)


def test_gnss_fix_is_skipped_when_glim_stays_silent():
    host = _pairing_host()
    host.glim_history.append((0.0, _pose(0.0)))
    host.gnss_pending.append((1.0, np.zeros(2), None))
    host.pair_gnss()
    assert host.gnss_pending and not host.gnss.fixes             # waiting
    host.gnss_pending.append((3.5, np.zeros(2), None))
    host.pair_gnss()
    assert len(host.gnss_pending) == 1 and not host.gnss.fixes   # 1.0 dropped (GLIM 3.5 s behind), 3.5 waits
    host.glim_history.append((5.0, _pose(5.0)))
    host.pair_gnss()
    assert not host.gnss_pending and not host.gnss.fixes         # nearest pose 1.5 s away: skipped


def test_gnss_keeps_pairing_while_glim_corrections_are_rejected():
    """EXP_NAV_065 R: after GLIM lost track every correction was rejected and no pose was published, so no fix
    was paired and the GNSS offset never saw the EKF run 3.7 m off. The rejected branch now remembers the held
    map -> odom x EKF pose: the fixes keep pairing with it, and the offset filter re-opens onto the error."""
    host = _pairing_host()
    host.gnss = bridge.GnssAnchor(start_translation=True)
    t = np.arange(0.0, 200.0, 0.2)
    truth_x = np.interp(t, [0, 20, 70, 120, 200], [0, 0, 25, 0, -2.0])    # stand, out and back, then 2 m west
    held_x = np.interp(t, [0, 120, 200], [0, 0, 1.7]) + truth_x * (t <= 120)  # EKF runs east after GLIM is lost
    held_x = np.where(t > 120, 1.7 * (t - 120) / 80.0, held_x)
    rng = np.random.default_rng(3)
    for k in range(len(t)):
        pose = np.eye(4)
        pose[0, 3] = held_x[k]
        host.remember_for_gnss(t[k] + 0.05, pose)                    # published (t <= 120) or rejected (t > 120)
        host.gnss_pending.append((t[k], np.array([truth_x[k], 0.0]) + rng.normal(0.0, 0.5, 2), None))
        host.pair_gnss()
    assert host.gnss.aligned and host.gnss.frozen
    error = abs(held_x[-1] + host.gnss.offset[0] - truth_x[-1])
    assert abs(held_x[-1] - truth_x[-1]) > 3.5 and error < 0.6


def test_remembered_poses_keep_their_order():
    host = _pairing_host()
    host.remember_for_gnss(1.0, _pose(1.0))
    host.remember_for_gnss(0.9, _pose(0.9))                              # older than the newest: ignored
    host.remember_for_gnss(1.0, _pose(5.0))                              # same stamp: ignored
    assert [h[0] for h in host.glim_history] == [1.0] and host.glim_history[0][1][0, 3] == 1.0


def test_silent_glim_leaves_the_ekf_pose_for_the_gnss_pairing():
    from types import SimpleNamespace
    host = _pairing_host()
    host.map_to_odom = _pose(10.0)
    stamp = {"s": 3.0}

    def lookup(target, source, when):
        sec = int(stamp["s"])
        return SimpleNamespace(header=SimpleNamespace(stamp=SimpleNamespace(sec=sec, nanosec=int((stamp["s"] - sec) * 1e9))),
                               transform=SimpleNamespace(translation=SimpleNamespace(x=1.0, y=0.0, z=0.0),
                                                         rotation=SimpleNamespace(x=0.0, y=0.0, z=0.0, w=1.0)))
    host.tf_buffer = SimpleNamespace(lookup_transform=lookup)
    host.glim_history.append((0.5, _pose(0.5)))
    bridge.LioMapBridge.remember_while_glim_is_silent(host)              # 2.5 s without a bridge pose
    assert host.glim_history[-1][0] == 3.0 and host.glim_history[-1][1][0, 3] == 11.0
    stamp["s"] = 4.0
    bridge.LioMapBridge.remember_while_glim_is_silent(host)              # 1.0 s after the last one: nothing
    assert len(host.glim_history) == 2
    host.gnss = None
    stamp["s"] = 9.0
    bridge.LioMapBridge.remember_while_glim_is_silent(host)              # without GNSS nothing is kept
    assert len(host.glim_history) == 2


def test_glim_back_in_another_frame_after_a_silence_is_re_anchored_on_the_ekf():
    """sim-v0.6 EXP_RELEASE_008 negative run 5: after a 115 s LiDAR outage GLIM came back 104 m off in
    steady corrections; every one was rejected and the map -> odom stayed frozen for the rest of the run."""
    held = pose(1.0, 0.0)                                     # map -> odom before the silence
    steady = [held @ pose(104.4 + 0.01 * (i % 3), 0.5, 0.01) for i in range(20)]
    ok = dict(max_m=0.5, max_rad=0.17, moved_m=3.0, max_moved_m=10.0)
    assert bridge.reanchor_after_silence(True, 20, 20, steady, **ok)
    assert not bridge.reanchor_after_silence(False, 20, 20, steady, **ok)       # no silence: the old gate decides
    assert not bridge.reanchor_after_silence(True, 19, 20, steady[1:], **ok)    # not enough of them yet
    wandering = [held @ pose(104.0 + 0.2 * i, 0.0) for i in range(20)]          # GLIM not settled
    assert not bridge.reanchor_after_silence(True, 20, 20, wandering, **ok)
    far = dict(ok, moved_m=12.0)                                                # dead reckoned too far
    assert not bridge.reanchor_after_silence(True, 20, 20, steady, **far)


def test_re_anchored_glim_corrects_the_ekf_with_its_relative_motion():
    """After the re-anchor the next correction is the held one, and GLIM's motion from there carries over."""
    map_to_odom = pose(0.3, -0.2, math.radians(2.0))
    odom = pose(5.0, 1.0, math.radians(30.0))
    held = map_to_odom @ odom
    glim = pose(110.0, -40.0, math.radians(75.0))             # GLIM's runaway frame after the silence
    fix = bridge.start_anchor(glim, held)
    assert np.allclose((fix @ glim) @ np.linalg.inv(odom), map_to_odom, atol=1e-9)
    # The rover drives 2 m ahead; the EKF slips 0.3 m short, GLIM sees the true 2 m.
    glim_next = glim @ pose(2.0, 0.0)
    odom_next = odom @ pose(1.7, 0.0)
    corrected = (fix @ glim_next) @ np.linalg.inv(odom_next)
    assert np.allclose((corrected @ odom_next)[:3, 3], (held @ pose(2.0, 0.0))[:3, 3], atol=1e-9)
