#!/usr/bin/env python3
"""Bridge GLIM LiDAR-inertial mapping to the canonical map products (MVP R6).

GLIM runs on private `glim_*` frames and topics. This node is the only producer of:

- TF `map -> odom`: T_map_base (from GLIM) * inverse(T_odom_base) (from the local
  EKF on /tf), republished at a fixed rate with the latest accepted correction;
- `/localization/pose`: base_link pose in `map` with GLIM's covariance.

The live 3D map (/mapping/points) comes from map_projection; GLIM's own corrected
global map stays on the private /glim_ros/map (published only when a submap
completes, at most every 10 s).

`map` is GLIM's world frame shifted so its origin is the base_link start pose:
T_map_glimmap = T_base_imu. A correction that jumps more than the configured
limits from the last accepted one is rejected (health gate) and the previous
`map -> odom` is held, so the EKF-driven `odom -> base_link` stays continuous.
A correction that persists for `accept_after_rejections` consecutive updates
(e.g. after a GLIM loop closure) is accepted, but only when those rejected candidates agree with
each other (`consistent`): a diverging GLIM keeps producing new, different corrections and was
accepted every 20 updates, up to 9e8 m away (R16 EXP_TERRAIN_004, 2026-11-25). The EKF-driven
`odom -> base_link` with the last good correction then carries the rover instead.

Level correction (R16, default on): `map` (GLIM world, gravity-aligned by the NAIVE start) and
`odom` (EKF with absolute IMU roll/pitch) are both level, so `map -> odom` is kept to translation
and yaw; GLIM's roll/pitch is dropped and the base attitude stays the EKF/IMU one. On the
rough-terrain plateau GLIM's roll/pitch wobbled 2-3 deg (p95) while turning in place (0.1 deg on
open ground) and tilted the far map points into false obstacles (EXP_TERRAIN_002). The height is
the EKF's too (map -> odom z held at its first value): GLIM's z wandered 15 cm on the plateau
(6 cm on open ground) while the rover only turned in place (its registration excludes the ground
band); the EKF integrates the track speed along the IMU attitude, so z changes only on slopes.

`map -> odom` keeps a current stamp while GLIM is silent (the held correction);
consumers that need a *current* localization (R12: survey evidence) use the stamp
of the last accepted correction on `/localization/pose` instead. Test hook (R12,
EXP_SURVEY_005): the runtime parameter `suspend_corrections` drops GLIM poses as
if GLIM had stopped tracking; default false.
"""

import math

from geometry_msgs.msg import PoseStamped, PoseWithCovarianceStamped, TransformStamped, Vector3Stamped
from nav_msgs.msg import Odometry
from sensor_msgs.msg import NavSatFix, NavSatStatus
import numpy as np
import rclpy
from rcl_interfaces.msg import SetParametersResult
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from rclpy.time import Time
from tf2_ros import Buffer, ExtrapolationException, TransformBroadcaster, TransformException, TransformListener

# compatibility/qos_profiles.yaml
STATE_RELIABLE = QoSProfile(
    reliability=ReliabilityPolicy.RELIABLE, durability=DurabilityPolicy.VOLATILE, history=HistoryPolicy.KEEP_LAST, depth=10
)
SENSOR_STREAM = QoSProfile(
    reliability=ReliabilityPolicy.BEST_EFFORT, durability=DurabilityPolicy.VOLATILE, history=HistoryPolicy.KEEP_LAST, depth=5
)


def matrix(position, orientation):
    x, y, z, w = orientation.x, orientation.y, orientation.z, orientation.w
    out = np.eye(4)
    out[:3, :3] = [
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ]
    out[:3, 3] = [position.x, position.y, position.z]
    return out


def from_xyz_rpy(xyz, rpy):
    roll, pitch, yaw = rpy
    cr, sr, cp, sp, cy, sy = (math.cos(roll), math.sin(roll), math.cos(pitch), math.sin(pitch), math.cos(yaw), math.sin(yaw))
    out = np.eye(4)
    out[:3, :3] = [
        [cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
        [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
        [-sp, cp * sr, cp * cr],
    ]
    out[:3, 3] = xyz
    return out


def quaternion(rotation):
    w = math.sqrt(max(0.0, 1.0 + np.trace(rotation))) / 2.0
    if w < 1e-6:  # 180-degree rotation: fall back to the largest diagonal axis
        axis = int(np.argmax(np.diag(rotation)))
        j, k = (axis + 1) % 3, (axis + 2) % 3
        s = math.sqrt(1.0 + rotation[axis, axis] - rotation[j, j] - rotation[k, k]) * 2.0
        q = [0.0, 0.0, 0.0, (rotation[k, j] - rotation[j, k]) / s]
        q[axis], q[j], q[k] = s / 4.0, (rotation[j, axis] + rotation[axis, j]) / s, (rotation[k, axis] + rotation[axis, k]) / s
        return q
    return [
        (rotation[2, 1] - rotation[1, 2]) / (4 * w),
        (rotation[0, 2] - rotation[2, 0]) / (4 * w),
        (rotation[1, 0] - rotation[0, 1]) / (4 * w),
        w,
    ]


def yaw_of(rotation):
    return math.atan2(rotation[1, 0], rotation[0, 0])


def heading_pose(pose: np.ndarray) -> np.ndarray:
    """The pose's translation and yaw only (roll and pitch dropped)."""
    c, s = math.cos(yaw_of(pose[:3, :3])), math.sin(yaw_of(pose[:3, :3]))
    out = np.eye(4)
    out[:2, :2] = [[c, -s], [s, c]]
    out[:3, 3] = pose[:3, 3]
    return out


def start_anchor(first_map_to_base: np.ndarray, first_odom_to_base: np.ndarray) -> np.ndarray:
    """Fixed map <- GLIM-world transform (yaw about z and translation) that puts the first GLIM pose
    where the EKF has the rover: map then starts at the start pose and heading.

    GLIM's world frame is gravity-aligned, but its first pose came with a random yaw of +-1.6-1.8 deg
    while the rover stood still at yaw 0 (EXP_TERRAIN_004 bag replays); the whole map was rotated by it
    and a goal 20 m away landed ~0.6 m off."""
    return heading_pose(first_odom_to_base) @ np.linalg.inv(heading_pose(first_map_to_base))


def plausible(change_m: float, moved_m: float, base_m: float, per_m: float) -> bool:
    """A held correction may move by base_m plus per_m per metre the EKF drove since it was accepted:
    track slip and odometry drift grow with distance, a GLIM failure does not need any. On the
    mountain GLIM drifted 0.6 -> 11.8 m in consistent steps while the rover only turned and slid
    in place (EXP_TERRAIN_004 hm7), so consistency alone accepted it."""
    return change_m <= base_m + per_m * moved_m


def turning_in_place(turned_rad: float, moved_m: float, turn_rad: float, hold_m: float) -> bool:
    """The rover turned at least turn_rad (summed |yaw change| of the EKF) but drove less than hold_m since
    the last accepted correction. GLIM then wobbles 0.1-0.2 m with every turn while the EKF and the truth
    stand still: on the mountain summit the bridge accepted those wobbles every ~2 s, the map pose
    crossed Nav2's 0.3 m goal tolerance back and forth and the rover turned on the spot for minutes
    (EXP_ROBUST_002 diagnosis). turn_rad <= 0 disables it."""
    return turn_rad > 0.0 and turned_rad >= turn_rad and moved_m < hold_m


def slew(current: np.ndarray, target: np.ndarray, max_m: float, max_rad: float) -> np.ndarray:
    """current moved toward target by at most max_m (translation) and max_rad (rotation angle): the
    rate-limited correction follows a plausible GLIM correction instead of holding it and jumping once
    accept_after rejections agree. On slipping tracks the EKF ran ahead of GLIM faster than the rate
    limit, the held correction jumped 0.3-0.6 m every ~2 s and the rover stopped 0.79 m off its goal
    (EXP_ROBUST_005 explore). Translation is interpolated in `current`'s parent frame, rotation by
    scaling the axis-angle of current^-1 target."""
    step = np.linalg.inv(current) @ target
    rot = step[:3, :3]
    angle = math.acos(max(-1.0, min(1.0, (float(np.trace(rot)) - 1.0) / 2.0)))
    dist = float(np.linalg.norm(target[:3, 3] - current[:3, 3]))
    f = min(1.0, max_m / dist if dist > 1e-9 else 1.0, max_rad / angle if angle > 1e-9 else 1.0)
    out = np.eye(4)
    if angle > 1e-9:
        axis = np.array([rot[2, 1] - rot[1, 2], rot[0, 2] - rot[2, 0], rot[1, 0] - rot[0, 1]])
        axis /= 2 * math.sin(angle)
        a = f * angle
        k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
        out[:3, :3] = current[:3, :3] @ (np.eye(3) + math.sin(a) * k + (1 - math.cos(a)) * k @ k)
    else:
        out[:3, :3] = current[:3, :3]
    out[:3, 3] = current[:3, 3] + f * (target[:3, 3] - current[:3, 3])
    return out


def glim_still_plausible(glim_map_to_base: np.ndarray, held_map_to_base: np.ndarray, dead_reckoned_m: float,
                         base_m: float, per_m: float, max_rad: float) -> bool:
    """After a degenerate stretch: does GLIM's pose still agree with the held correction + EKF dead reckoning
    within what slip over dead_reckoned_m explains (plausible()) and max_rad of yaw? Then GLIM did not run
    away and is kept; re-anchoring it on the dead-reckoned pose would make the EKF's slip error permanent.
    Sparse but sufficient features near the R18 lanes (smallest observability 1.1-2.1) triggered the gate,
    the re-anchor baked 1.0-1.5 m of track-slip error in (EXP_ROBUST_003 explore 4). On the Z6 plain GLIM
    stood still while the rover drove, which is implausible after a metre or two, and is re-anchored."""
    delta = np.linalg.inv(held_map_to_base) @ glim_map_to_base
    return (plausible(float(np.linalg.norm(delta[:2, 3])), dead_reckoned_m, base_m, per_m)
            and abs(yaw_of(delta[:3, :3])) <= max_rad)


def returning(before: np.ndarray, candidate: np.ndarray, moved_m: float, base_m: float, per_m: float,
              max_m: float, max_rad: float) -> bool:
    """Is candidate back at the correction held before the last persistent jump (within the health limits
    max_m / max_rad and what slip over moved_m explains)? A persistent GLIM excursion of 0.74 m near the
    rough lane's start was accepted; GLIM came back 1.05-1.37 m away from it while the rover stood
    (blocked by the misplaced map), the plausibility budget had restarted at the jump and every return
    was rejected: the rover stayed 0.9 m off and the goal aborted (EXP_ROBUST_003 explore 5)."""
    delta = np.linalg.inv(before) @ candidate
    change_m = float(np.linalg.norm(delta[:3, 3]))
    return change_m <= max_m and abs(yaw_of(delta[:3, :3])) <= max_rad and plausible(change_m, moved_m, base_m, per_m)


def still_settled(still_s: float, after_s: float, rejections: int, accept_after: int, candidates,
                  jump_m: float, jump_rad: float, spread_m: float, max_m: float, max_rad: float) -> bool:
    """Accept a held correction while the rover stands still (EXP_LOC_004, 2026-12-08)?

    Track slip on the 15 deg climb ran the EKF 0.56-0.74 m ahead of GLIM; at the top the correction was over
    the per-update jump limit, so it was neither slewed nor (plausibility budget: little driven since the last
    accept) accepted, and the turn-in-place hold kept it too. With the published pose 0.7 m off, the map gate
    saw the platform edge in the turning sweep and zeroed every turn: the rover stood there until the test
    timed out and only the teleop step let the correction in (EXP_LOC_002 run 5, EXP_LOC_003 slopes run 2).
    The gates guard against GLIM drifting while the rover drives, turns or slides (consistent steps, 0.1-0.2 m
    turn wobble). Standing still for after_s with the last accept_after candidates within spread_m and the jump
    under max_m / max_rad, GLIM is matching a static scene and the correction is accepted, once per standing
    period (a slowly drifting GLIM cannot walk the map metres away in 1 m steps). after_s <= 0 disables it."""
    return (after_s > 0.0 and still_s >= after_s and rejections >= accept_after and len(candidates) >= accept_after
            and jump_m <= max_m and jump_rad <= max_rad and consistent(candidates, spread_m, max_rad))


def consistent(candidates, max_m: float, max_rad: float) -> bool:
    """True when every candidate map -> odom lies within (max_m, max_rad) of the newest one."""
    newest_inv = np.linalg.inv(candidates[-1])
    for candidate in candidates[:-1]:
        delta = newest_inv @ candidate
        if float(np.linalg.norm(delta[:3, 3])) > max_m or abs(yaw_of(delta[:3, :3])) > max_rad:
            return False
    return True


def reanchor_after_silence(relocking: bool, rejections: int, accept_after: int, candidates, max_m: float,
                           max_rad: float, moved_m: float, max_moved_m: float) -> bool:
    """After a GLIM silence, GLIM came back in another frame: re-anchor it on the EKF estimate.

    The corrections after the silence agree with each other (accept_after of them within max_m /
    max_rad, so GLIM tracks the rover again) but are too far from the held one to be plausible:
    during the silence GLIM integrated the IMU alone and its pose ran away. sim-v0.6 EXP_RELEASE_008
    negative run 5: a 115 s LiDAR outage, GLIM returned 103.8-104.4 m off and steady; every later
    correction was rejected, so the map -> odom stayed frozen on the EKF and no /localization/pose was
    published for the rest of the run. Re-anchoring keeps the dead-reckoned pose (its error is not
    removed, GNSS may bound it) and lets GLIM's relative motion correct the EKF again. Only when the
    EKF drove at most max_moved_m since the last accepted correction (beyond it the dead-reckoned
    pose is not trusted, like degeneracy_dead_reckoning_m)."""
    return (relocking and rejections >= accept_after and len(candidates) >= accept_after
            and consistent(candidates, max_m, max_rad) and moved_m <= max_moved_m)


class DegeneracyGate:
    """R18.2: GLIM's corrections are held while the scans do not pin x, y and yaw.

    observe() takes the smallest eigenvalue of terrain_hazards.planar_observability per evaluated scan
    (glim_ground_thinning, /glim_ros/observability). Below min_eig the gate closes; it reopens after
    clear_n consecutive scans at or above clear_factor x min_eig (hysteresis), and reports the reopening
    once (pop_recovered) so the bridge can re-anchor instead of taking the drift GLIM collected meanwhile
    (EXP_TERRAIN_004: on a bare plain GLIM ran away 1.5-14 m). min_eig <= 0 disables it."""

    def __init__(self, min_eig: float, clear_factor: float = 1.5, clear_n: int = 3):
        self.min_eig, self.clear_factor, self.clear_n = min_eig, clear_factor, clear_n
        self.degenerate = False
        self.good = 0
        self.recovered = False
        self.since = None
        self.last = None

    def observe(self, stamp: float, smallest: float):
        self.last = smallest
        if self.min_eig <= 0.0:
            return None
        if smallest < self.min_eig:
            self.good = 0
            if not self.degenerate:
                self.degenerate, self.since = True, stamp
                return "entered"
        elif self.degenerate:
            self.good = self.good + 1 if smallest >= self.clear_factor * self.min_eig else 0
            if self.good >= self.clear_n:
                self.degenerate, self.recovered, self.good = False, True, 0
                return "recovered"
        return None

    def pop_recovered(self) -> bool:
        out, self.recovered = self.recovered, False
        return out


class OdomAnchor:
    """glim_pose_source "hybrid": GLIM's odometry held on GLIM's global pose by a fixed alignment.

    On the mountain descent the global pose drifted ~1 m with wrong loop corrections while the
    odometry held (EXP_TERRAIN_004 thin_m1: global-odom 0.27 -> 1.01 m); the odometry alone never
    relocalises after a LiDAR outage (5 -> 145 m, flat_f4). So the pose is anchor x odometry, and the
    anchor (global <- odometry) is re-taken only from a settled global pose: at the start, after a GLIM
    silence longer than gap_s, and when the anchored odometry stays more than reanchor_m away from
    the global pose for settle_n updates (an odometry runaway). Until the global pose has settled
    (settle_n consecutive alignments within settle_m) the global pose itself is used."""

    def __init__(self, gap_s: float = 2.0, reanchor_m: float = 2.0, settle_n: int = 20, settle_m: float = 0.05):
        self.gap_s, self.reanchor_m, self.settle_n, self.settle_m = gap_s, reanchor_m, settle_n, settle_m
        self.anchor = None
        self.last_stamp = None
        self.settling = []   # recent global <- odometry alignments while following the global pose
        self.apart = 0       # consecutive updates with the anchored odometry far from the global pose
        self.reason = "start"

    def update(self, stamp: float, global_pose: np.ndarray, odom_pose: np.ndarray):
        """Returns (pose to use, message or None)."""
        message = None
        if self.anchor is not None and self.last_stamp is not None and stamp - self.last_stamp > self.gap_s:
            self.anchor, self.settling, self.reason = None, [], "GLIM silence"
            message = f"hybrid: following the global pose after {stamp - self.last_stamp:.1f} s of GLIM silence"
        self.last_stamp = stamp
        if self.anchor is not None:
            anchored = self.anchor @ odom_pose
            if float(np.linalg.norm(anchored[:3, 3] - global_pose[:3, 3])) > self.reanchor_m:
                self.apart += 1
                if self.apart >= self.settle_n:
                    self.anchor, self.settling, self.apart, self.reason = None, [], 0, "odometry runaway"
                    message = "hybrid: odometry left the global pose; following the global pose"
            else:
                self.apart = 0
            if self.anchor is not None:
                return anchored, message
        alignment = global_pose @ np.linalg.inv(odom_pose)
        self.settling = (self.settling + [alignment])[-self.settle_n:]
        if len(self.settling) >= self.settle_n and all(
                float(np.linalg.norm(a[:3, 3] - alignment[:3, 3])) <= self.settle_m
                and abs(yaw_of(np.linalg.inv(alignment) @ a)) <= 0.01 for a in self.settling):
            self.anchor, self.settling = alignment, []
            message = f"hybrid: anchored the odometry on the settled global pose ({self.reason})"
        return global_pose, message


def enu_of(lat_deg: float, lon_deg: float, lat0_deg: float, lon0_deg: float) -> np.ndarray:
    """Local east/north metres of a WGS84 fix around a reference fix (equirectangular; < 0.1 % error within
    a few km). Only differences are used: the result is never presented as a georeference."""
    r = 6378137.0
    return np.array([math.radians(lon_deg - lon0_deg) * r * math.cos(math.radians(lat0_deg)),
                     math.radians(lat_deg - lat0_deg) * r])


def fit_rigid_2d(source: np.ndarray, target: np.ndarray):
    """(theta, t) minimising sum |R(theta) source_i + t - target_i|^2 (2D Kabsch)."""
    a = source - source.mean(axis=0)
    b = target - target.mean(axis=0)
    theta = math.atan2(float(np.sum(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0])), float(np.sum(a[:, 0] * b[:, 0] + a[:, 1] * b[:, 1])))
    c, s = math.cos(theta), math.sin(theta)
    rot = np.array([[c, -s], [s, c]])
    return theta, target.mean(axis=0) - rot @ source.mean(axis=0)


class GnssStillHold:
    """Applied GNSS offset while the EKF stands still (EXP_LOC_003, 2026-12-07).

    After the GNSS alignment the offset filter is a random walk: with the rover standing on the plateau the
    published map -> base_link moved 24-27 cm peak to peak and the tank shook in RViz and on the ground station
    (owner, 2026-12-07 demo; EXP_LOC_001). GLIM's own correction stood still (0.04 cm without GNSS). Holding the
    whole published correction instead (EXP_LOC_002) let it differ from the internal one by up to 0.5 m and the
    map gate saw the 15 deg platform edge in the turning sweep (slopes 3/5). Only the GNSS part is held now:
    - still (EKF still for after_s): the applied offset stays; only if the filter's offset gets farther than
      hold_m from it (a real step, e.g. a re-opened filter) it follows at the normal rate until within settle_m;
    - moving: it follows the filter at the normal rate (gnss_max_rate_mps), as before.
    GLIM's correction, its gates and the rate limits are unchanged; enabled = False is the old behaviour."""

    def __init__(self, enabled=True, speed_mps=0.02, yaw_radps=0.02, after_s=1.0, hold_m=0.5, settle_m=0.02):
        self.enabled, self.speed, self.yaw_rate, self.after = enabled, speed_mps, yaw_radps, after_s
        self.hold_m, self.settle_m = hold_m, settle_m
        self.prev = None          # (t, odom xy, odom yaw)
        self.still_since = None
        self.still = False
        self.catching_up = False

    def motion(self, t: float, odom_xy, odom_yaw: float) -> bool:
        """Feed the EKF pose (odom -> base_link) at each GLIM update; returns whether the rover stands still."""
        xy = np.asarray(odom_xy, float)
        if self.prev is not None and t > self.prev[0]:
            dt = t - self.prev[0]
            moved = float(np.linalg.norm(xy - self.prev[1]))
            turned = abs(math.atan2(math.sin(odom_yaw - self.prev[2]), math.cos(odom_yaw - self.prev[2])))
            if moved <= self.speed * dt and turned <= self.yaw_rate * dt:
                self.still_since = self.prev[0] if self.still_since is None else self.still_since
            else:
                self.still_since = None
            self.still = self.still_since is not None and t - self.still_since >= self.after
        self.prev = (t, xy.copy(), odom_yaw)
        return self.still

    def still_for(self, t: float) -> float:
        """Seconds the EKF has stood still at t (0 while moving)."""
        return 0.0 if self.still_since is None else max(0.0, t - self.still_since)

    def step(self, applied: np.ndarray, target: np.ndarray, limit_m: float) -> np.ndarray:
        """Next applied offset: toward target by at most limit_m, unless held."""
        step = np.asarray(target, float) - applied
        norm = float(np.linalg.norm(step))
        if self.enabled and self.still:
            if norm > self.hold_m:
                self.catching_up = True
            elif norm <= self.settle_m:
                self.catching_up = False
            if not self.catching_up:
                return applied
        else:
            self.catching_up = False
        return applied + (step if norm <= limit_m else step * (limit_m / norm))


class GnssAnchor:
    """GNSS bound on GLIM drift (ROS 1.5.0, ADR 2026-12-01): a slowly varying map-frame offset.

    On the sparse open rough lane GLIM's along-track error reached 0.6-1.5 m while driving (EXP_ROBUST_003,
    7/10). Pairs (antenna position from GNSS in local east/north, antenna position from the bridge's GLIM pose
    in `map`) are collected; once the antenna positions span min_extent_m the rigid east/north -> map
    alignment is fitted (Kabsch, refitted every refit_s on the corrected positions), and a 2D random-walk
    Kalman filter estimates offset = GNSS-in-map - GLIM. A fix whose innovation fails the chi-square gate is
    skipped; reset_after consecutive failures re-open the filter (a real step, e.g. a relocalised GLIM).
    Before the alignment the offset is zero: GNSS never moves `map` without enough geometry. White
    simulated GNSS noise averages out; real multipath/atmosphere is correlated and averages less."""

    def __init__(self, sigma_m: float = 0.5, drift_m_per_sqrt_s: float = 0.05, min_extent_m: float = 10.0,
                 min_pairs: int = 50, gate_chi2: float = 13.8, reset_after: int = 25, refit_s: float = 5.0,
                 max_pairs: int = 5000, initial_sigma_m: float = 0.3, still_mps: float = 0.05, min_still: int = 25,
                 start_translation: bool = False, freeze_after_m: float = 40.0, start_radius_m: float = 0.2):
        self.start_translation, self.freeze_after_m = start_translation, freeze_after_m
        # EXP_NAV_060: the start block ends when GLIM has left the start position by start_radius_m. It ended on
        # the first pair faster than still_mps (1 cm per 0.2 s at 5 Hz): a freshly started GLIM jitters more than
        # that, the block closed with < min_still fixes and the fit fell back to the whole-mission refit (EXP_NAV_059
        # c1: no freeze, loc err 0.43 / 0.88 m; the battery now starts 9 s after the stack, EXP_LOC_007 stood 5 min).
        self.start_radius_m = start_radius_m
        self.path_m, self.frozen = 0.0, False  # GLIM path length; alignment no longer refitted (EXP_LOC_007)
        # EXP_LOC_007: sums over the fixes taken before GLIM first moved (map is GLIM's start pose there, so
        # GLIM's error is zero by construction); kept apart from pairs, which are thinned when long
        self.start_open, self.start_n = True, 0
        self.start_en, self.start_glim = np.zeros(2), np.zeros(2)
        self.sigma2 = sigma_m ** 2
        self.q = drift_m_per_sqrt_s ** 2
        self.min_extent, self.min_pairs = min_extent_m, min_pairs
        self.gate, self.reset_after, self.refit_s, self.max_pairs = gate_chi2, reset_after, refit_s, max_pairs
        self.p0 = initial_sigma_m ** 2
        self.still_mps, self.min_still = still_mps, min_still
        self.pairs = []  # (t, east/north, glim antenna xy in map, offset at t)
        self.theta, self.t = None, None
        self.offset = np.zeros(2)
        self.p = np.full(2, self.p0)
        self.last_t = None
        self.last_fit = None
        self.failed = 0

    @property
    def aligned(self) -> bool:
        return self.theta is not None

    def to_map(self, en: np.ndarray) -> np.ndarray:
        c, s = math.cos(self.theta), math.sin(self.theta)
        return np.array([[c, -s], [s, c]]) @ en + self.t

    def fit(self):
        """Rotation from all pairs; translation from the pairs where GLIM stood still when there are
        enough of them: GLIM's error grows while driving (along-track) and shrinks at rest, and a
        translation fitted over a drive took up part of that error (synthetic lane: +0.5 m bias).
        Fitted to GLIM's own positions, never to the corrected ones: refitting to the corrected
        positions kept the first fit's rotation error (10 m of fixes, ~0.6 deg) and the rover ended a
        29 m lane 0.6 m to the side (EXP_ROBUST_003 plan C run 9). GLIM's heading is good; its error is
        mostly along the track, which does not tilt the fit."""
        pairs = self.pairs
        source = np.array([pr[1] for pr in pairs])
        target = np.array([pr[2] for pr in pairs])
        if self.start_translation and self.start_n >= self.min_still:
            # EXP_LOC_007: refitting to GLIM's positions for the whole mission pulled the alignment onto
            # GLIM's error wherever the rover stood long: 240 s on the ramp with GLIM 0.41 m off, the GNSS
            # correction there went to zero (EXP_NAV_034 c2); a pinned translation alone moved the pull into
            # the rotation (synthetic: 0.52 m). The east/north -> map transform is a constant: translation
            # from the start block (GLIM's error is zero there by construction), rotation about it from the
            # first freeze_after_m of GLIM's path (its error is smallest then), then frozen; the offset filter
            # corrects GLIM from there on. Correlated real GNSS error at the start stays in the fit (RTK: cm).
            s0, g0 = self.start_en / self.start_n, self.start_glim / self.start_n
            a, b = source - s0, target - g0
            self.theta = math.atan2(float(np.sum(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0])),
                                    float(np.sum(a[:, 0] * b[:, 0] + a[:, 1] * b[:, 1])))
            c, s = math.cos(self.theta), math.sin(self.theta)
            self.t = g0 - np.array([[c, -s], [s, c]]) @ s0
            self.frozen = self.path_m >= self.freeze_after_m
            return
        self.theta, self.t = fit_rigid_2d(source, target)
        still = np.array([pr[4] for pr in pairs])
        if still.sum() >= self.min_still:
            c, s = math.cos(self.theta), math.sin(self.theta)
            rot = np.array([[c, -s], [s, c]])
            self.t = np.mean(target[still] - source[still] @ rot.T, axis=0)

    def add(self, t: float, en: np.ndarray, glim_xy: np.ndarray, variance=None):
        """One fix (antenna east/north) against the GLIM antenna position in map at the same time.
        Returns an event message (aligned / reset) or None."""
        glim_xy = np.asarray(glim_xy, float)
        still = False
        if self.pairs and t > self.pairs[-1][0]:
            still = float(np.linalg.norm(glim_xy - self.pairs[-1][2])) / (t - self.pairs[-1][0]) < self.still_mps
        if self.pairs and not still:
            self.path_m += float(np.linalg.norm(glim_xy - self.pairs[-1][2]))
        start_event = None
        if self.start_open and self.start_n and \
                float(np.linalg.norm(glim_xy - self.start_glim / self.start_n)) > self.start_radius_m:
            self.start_open = False  # GLIM left the start position: the start block is over for good
            if self.start_translation:
                start_event = f"GNSS start block closed after {self.start_n} fixes" + \
                    ("" if self.start_n >= self.min_still else f" (< {self.min_still}: whole-mission fit)")
        if self.start_open:
            self.start_n += 1
            self.start_en = self.start_en + np.asarray(en, float)
            self.start_glim = self.start_glim + glim_xy
        self.pairs.append((t, np.asarray(en, float), glim_xy, self.offset.copy(), still))
        if len(self.pairs) > self.max_pairs:
            self.pairs = self.pairs[::2]  # keep the geometry, halve the density
        event = start_event
        if not self.aligned:
            points = np.array([pr[1] for pr in self.pairs])
            extent = float(np.max(np.linalg.norm(points - points.mean(axis=0), axis=1)))
            if len(self.pairs) < self.min_pairs or extent < self.min_extent:
                return event
            self.fit()
            self.last_fit, self.last_t = t, t
            return f"GNSS aligned to map: rotation {math.degrees(self.theta):+.1f} deg from {len(self.pairs)} fixes " \
                   f"spanning {extent:.1f} m"
        if t - self.last_fit >= self.refit_s and not self.frozen:
            self.fit()
            self.last_fit = t
            if self.frozen:
                event = f"GNSS alignment frozen after {self.path_m:.0f} m: rotation {math.degrees(self.theta):+.2f} deg"
        dt = max(0.0, t - self.last_t)
        self.last_t = t
        self.p = self.p + self.q * dt
        r = self.sigma2 if variance is None else max(float(variance), 1e-4)
        innovation = self.to_map(np.asarray(en, float)) - np.asarray(glim_xy, float) - self.offset
        s = self.p + r
        if float(np.sum(innovation ** 2 / s)) > self.gate:
            self.failed += 1
            if self.failed < self.reset_after:
                return None
            self.p = np.full(2, self.p0 + float(np.sum(innovation ** 2)) / 2.0)
            event = f"GNSS disagreed for {self.failed} fixes: offset filter re-opened"
            self.failed = 0
            s = self.p + r
        else:
            self.failed = 0
        gain = self.p / s
        self.offset = self.offset + gain * innovation
        self.p = (1.0 - gain) * self.p
        return event


class LioMapBridge(Node):
    def __init__(self):
        super().__init__("lio_map_bridge")
        imu_xyz = self.declare_parameter("imu_xyz", [0.0, 0.0, 0.0]).value
        imu_rpy = self.declare_parameter("imu_rpy", [0.0, 0.0, 0.0]).value
        self.max_jump_m = self.declare_parameter("max_correction_jump_m", 0.5).value
        self.max_jump_rad = self.declare_parameter("max_correction_jump_rad", 0.17).value
        self.accept_after = self.declare_parameter("accept_after_rejections", 20).value
        self.plausible_base_m = float(self.declare_parameter("plausible_correction_base_m", 0.5).value)
        self.plausible_per_m = float(self.declare_parameter("plausible_correction_per_m", 0.5).value)
        self.accepted_odom_xy = None  # odom -> base_link xy when the held correction was accepted
        self.accepted_map_to_odom = None  # the correction accepted then (slew plausibility is judged from it)
        # R18: a too-fast but plausible correction is slewed toward at the rate limit instead of held
        # (slew()); off reproduces the hold-then-jump behaviour of sim-v0.3.
        self.slew_on = bool(self.declare_parameter("slew_rate_limited_corrections", True).value)
        self.prev_odom_xy = None  # odom -> base_link xy at the previous GLIM pose (per-update motion)
        self.slewed = 0
        # R18: the correction (and odom xy) accepted before the last persistent jump; a candidate back at it is
        # slewed to (returning()) for return_window_m of driving after the jump. 0 disables it.
        self.return_window_m = float(self.declare_parameter("return_window_m", 10.0).value)
        self.before_jump = None
        # R18: corrections beyond the rate limit are held while the rover turns in place (turning_in_place()).
        self.turn_hold_rad = float(self.declare_parameter("turn_hold_rad", 0.5).value)
        self.turn_hold_m = float(self.declare_parameter("turn_hold_m", 0.3).value)
        self.turned_rad = 0.0  # summed |EKF yaw change| since the last accepted correction
        self.prev_odom_yaw = None
        self.turn_held = 0
        # Per-update rate limit: at 10 Hz a 0.5 m per-update jump limit let a runaway GLIM odometry move
        # the correction 4-7 m in 7 s in small steps (EXP_TERRAIN_004 g5/g6, mountain foot).
        # 0.1 m + 0.5 x moved per update (1.2 m/s at 10 Hz) still let it through (g7/g8); with GLIM
        # odometry as the source a real correction changes by millimetres per update (slip ~0.1 m/s).
        self.rate_base_m = float(self.declare_parameter("correction_rate_base_m", 0.02).value)
        self.rate_per_m = float(self.declare_parameter("correction_rate_per_m", 0.25).value)
        self.rate_yaw_rad = float(self.declare_parameter("correction_rate_yaw_rad", 0.02).value)  # EKF yaw is IMU-based
        # Re-lock: after GLIM was silent longer than relock_gap_s (LiDAR outage), its first corrections are a
        # fresh fix, not a drift: the rate and distance limits do not apply, only a consistent run of
        # accept_after candidates (translation and yaw). The rate limit alone rejected the relocalisation
        # and the survey stayed "localization not current" (EXP_SURVEY_006 regression, 2026-11-29).
        self.relock_gap = float(self.declare_parameter("relock_gap_s", 2.0).value)
        self.relocking = False
        self.last_glim_stamp = None
        tf_rate_hz = self.declare_parameter("tf_rate_hz", 20.0).value
        self.suspended = bool(self.declare_parameter("suspend_corrections", False).value)
        self.level = bool(self.declare_parameter("level_correction", True).value)
        self.anchor_to_start = bool(self.declare_parameter("anchor_map_to_start", True).value)
        # GLIM back in another frame after a silence: re-anchor it on the EKF (reanchor_after_silence);
        # needs anchor_map_to_start (the fixed map <- GLIM-world transform is what is re-anchored).
        self.silence_reanchor = bool(self.declare_parameter("reanchor_after_silence", True).value)
        self.silence_reanchor_max_m = float(self.declare_parameter("reanchor_after_silence_max_dead_reckoning_m",
                                                                   10.0).value)
        self.silence_reanchored = 0
        self.degeneracy = DegeneracyGate(float(self.declare_parameter("degeneracy_min_eig", 0.0).value))
        if self.degeneracy.min_eig > 0.0:
            self.create_subscription(Vector3Stamped, "/glim_ros/observability", self.on_observability, 10)
        # simulation placeholder: how far the EKF alone carries the map pose while GLIM is degenerate
        self.dead_reckoning_max_m = float(self.declare_parameter("degeneracy_dead_reckoning_m", 10.0).value)
        self.dead_reckoning_from, self.dead_reckoned_m = None, 0.0
        self.start_fix = None  # start_anchor(), taken from the first GLIM pose
        self.level_z = None  # map -> odom z under level_correction (held; optionally follows GLIM)
        # level_z_time_constant_s > 0 makes the z follow GLIM's height with a first-order filter, frozen
        # while turning and shortly after. Off by default: GLIM's height is weak (the ground band is not
        # matched) and jumped ~0.3 m after a LiDAR outage; followed, that jump became permanent map
        # obstacles (R12 EXP_SURVEY_006 regression, 2026-11-25). map_projection's ground-contact
        # correction keeps the map consistent with the EKF height drift instead (EXP_TERRAIN_003).
        self.level_z_tau = float(self.declare_parameter("level_z_time_constant_s", 0.0).value)
        self.level_z_max_yaw_rate = float(self.declare_parameter("level_z_max_yaw_rate", 0.2).value)
        self.level_z_turn_hold = float(self.declare_parameter("level_z_turn_hold_s", 2.0).value)
        self.last_glim = None  # (stamp s, yaw) of the previous GLIM pose
        self.last_turn = -math.inf  # stamp of the last GLIM pose seen turning
        # The follower tracks GLIM's height changes, not its absolute height: a step larger than
        # level_z_max_step_m between consecutive GLIM poses, or any change across a GLIM silence (LiDAR
        # outage), is absorbed into level_z_offset instead of moving the map. The follower also moved
        # while the gate rejected the correction (it ran first), so it now commits only on acceptance
        # (EXP_TERRAIN_004 evening: with the follower on, 4.1 m2 false obstacles after a LiDAR outage;
        # with it off the mountain map was 0.45 m high and the rover stopped below the summit).
        self.level_z_max_step = float(self.declare_parameter("level_z_max_step_m", 0.1).value)
        self.level_z_offset = 0.0
        self.last_glim_z = None
        self.add_on_set_parameters_callback(self.on_parameters)

        self.base_to_imu = from_xyz_rpy(imu_xyz, imu_rpy)
        self.imu_to_base = np.linalg.inv(self.base_to_imu)
        self.map_to_odom = None
        self.covariance = None
        self.rejected = 0
        self.consecutive_rejections = 0
        self.rejected_candidates = []  # the current run of rejected corrections
        self.pending = None  # GLIM pose waiting for odom -> base_link at its stamp

        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        self.tf_broadcaster = TransformBroadcaster(self)
        self.pose_pub = self.create_publisher(PoseWithCovarianceStamped, "/localization/pose", STATE_RELIABLE)
        # ROS 1.5.0 (ADR 2026-12-01): /sensors/gnss/fix bounds GLIM's drift (GnssAnchor). The bridge stays the
        # sole map -> odom owner; the offset is added to the published map -> odom and /localization/pose only,
        # the health gate keeps working on GLIM's own correction. No fix, no geometry yet: no correction.
        self.gnss = None
        self.gnss_offset = np.zeros(2)       # applied (rate-limited) offset
        self.gnss_ref = None                 # (lat0, lon0) of the first fix: east/north origin
        self.gnss_lever = None               # gnss_link in base_link (static TF), metres
        self.glim_history = []               # (stamp s, map -> base_link before the GNSS offset)
        self.gnss_last = None
        self.gnss_pending = []               # (stamp s, east/north, variance) waiting for GLIM's pose (EXP_NAV_060)
        self.gnss_pair_wait_s = 2.0
        if bool(self.declare_parameter("gnss_correction", False).value):
            self.gnss = GnssAnchor(
                sigma_m=float(self.declare_parameter("gnss_sigma_m", 0.5).value),
                drift_m_per_sqrt_s=float(self.declare_parameter("gnss_drift_m_per_sqrt_s", 0.05).value),
                min_extent_m=float(self.declare_parameter("gnss_min_extent_m", 10.0).value),
                # EXP_LOC_007: east/north -> map translation from the start block (GnssAnchor.fit)
                start_translation=bool(self.declare_parameter("gnss_translation_from_start", True).value))
            self.gnss_max_rate = float(self.declare_parameter("gnss_max_rate_mps", 0.2).value)
            self.create_subscription(NavSatFix, "/sensors/gnss/fix", self.on_gnss, SENSOR_STREAM)
        # EXP_LOC_003: the applied GNSS offset is held while the EKF stands still (GnssStillHold)
        self.gnss_hold = GnssStillHold(
            enabled=bool(self.declare_parameter("gnss_still_hold", True).value),
            speed_mps=float(self.declare_parameter("still_speed_mps", 0.02).value),
            yaw_radps=float(self.declare_parameter("still_yaw_rate_radps", 0.02).value),
            after_s=float(self.declare_parameter("still_after_s", 1.0).value),
            hold_m=float(self.declare_parameter("gnss_still_hold_m", 0.5).value))
        # EXP_LOC_004: a held, consistent correction is accepted after the EKF stood still this long
        # (still_settled()); 0 disables it (old behaviour).
        self.still_accept_s = float(self.declare_parameter("still_accept_s", 3.0).value)
        self.still_accept_spread_m = float(self.declare_parameter("still_accept_spread_m", 0.05).value)
        self.still_accept_max_m = float(self.declare_parameter("still_accept_max_m", 1.0).value)
        self.still_accepted = 0
        self.still_accept_episode = None  # still_since of the standing period that already used its accept
        # glim_pose_source: "global" (GLIM's globally corrected pose, loop closures included), "odom"
        # (its odometry estimate only) or "hybrid" (the odometry on a settled global anchor, OdomAnchor).
        # With the ground thinned, the global map closed wrong loops on flat
        # ground (submap overlap counted the ground) and moved the pose 2-4 m at the mountain foot while
        # the odometry held (EXP_TERRAIN_004, 2026-11-29).
        self.pose_source = self.declare_parameter("glim_pose_source", "global").value
        if self.pose_source == "odom":
            self.create_subscription(Odometry, "/glim_ros/odom", self.on_odom, 10)
        elif self.pose_source == "hybrid":
            self.anchor = OdomAnchor(gap_s=self.relock_gap,
                                     reanchor_m=float(self.declare_parameter("hybrid_reanchor_m", 2.0).value))
            self.hybrid_global, self.hybrid_odom = {}, {}  # stamp ns -> (msg, matrix) awaiting the other one
            self.create_subscription(Odometry, "/glim_ros/odom", self.on_hybrid_odom, 10)
            self.create_subscription(PoseStamped, "/glim_ros/pose", self.on_hybrid_global, 10)
        else:
            self.create_subscription(PoseStamped, "/glim_ros/pose", self.on_pose, 10)
        self.create_subscription(PoseWithCovarianceStamped, "/glim_ros/pose_corrected_with_cov", self.on_covariance, 10)
        self.timer_period = 1.0 / tf_rate_hz
        self.create_timer(self.timer_period, self.on_timer)

    def on_parameters(self, parameters):
        for parameter in parameters:
            if parameter.name == "suspend_corrections":
                self.suspended = bool(parameter.value)
                self.get_logger().warn(f"test hook: GLIM corrections {'suspended' if self.suspended else 'resumed'}")
        return SetParametersResult(successful=True)

    def on_observability(self, msg):
        change = self.degeneracy.observe(msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9, msg.vector.x)
        if change == "entered":
            self.get_logger().warn(f"GLIM degenerate (smallest observability {msg.vector.x:.1f} < "
                                   f"{self.degeneracy.min_eig:.1f}): holding map -> odom, EKF dead reckoning")
        elif change == "recovered":
            self.get_logger().warn(f"GLIM observability back ({msg.vector.x:.1f}): re-anchoring on the next pose")

    def on_covariance(self, msg):
        self.covariance = list(msg.pose.covariance)

    def on_odom(self, msg):
        pose = PoseStamped()
        pose.header = msg.header
        pose.pose = msg.pose.pose
        self.on_pose(pose)

    def on_hybrid_global(self, msg):
        self.hybrid_pair(msg.header, global_msg=msg)

    def on_hybrid_odom(self, msg):
        self.hybrid_pair(msg.header, odom_msg=msg)

    def hybrid_pair(self, header, global_msg=None, odom_msg=None):
        key = header.stamp.sec * 1_000_000_000 + header.stamp.nanosec
        if global_msg is not None:
            self.hybrid_global[key] = global_msg
        if odom_msg is not None:
            self.hybrid_odom[key] = odom_msg
        for store in (self.hybrid_global, self.hybrid_odom):  # GLIM publishes both per frame
            for old in [k for k in store if k < key - 2_000_000_000]:
                del store[old]
        if key not in self.hybrid_global or key not in self.hybrid_odom:
            return
        g, o = self.hybrid_global.pop(key), self.hybrid_odom.pop(key)
        pose_matrix, message = self.anchor.update(
            key * 1e-9, matrix(g.pose.position, g.pose.orientation), matrix(o.pose.pose.position, o.pose.pose.orientation))
        if message:
            self.get_logger().warn(message)
        pose = PoseStamped()
        pose.header = g.header
        pose.pose.position.x, pose.pose.position.y, pose.pose.position.z = map(float, pose_matrix[:3, 3])
        q = quaternion(pose_matrix[:3, :3])
        pose.pose.orientation.x, pose.pose.orientation.y, pose.pose.orientation.z, pose.pose.orientation.w = q
        self.on_pose(pose)

    def on_pose(self, msg):
        if self.suspended:
            return  # test hook: as if GLIM had stopped tracking (map -> odom held, no /localization/pose)
        self.pending = msg
        self.process_pending()

    def on_timer(self):
        self.process_pending()
        self.remember_while_glim_is_silent()
        if self.gnss is not None:
            self.gnss_offset = self.gnss_hold.step(self.gnss_offset, self.gnss.offset,
                                                   self.gnss_max_rate * self.timer_period)
        self.publish_tf()

    def on_gnss(self, msg):
        if msg.status.status < NavSatStatus.STATUS_FIX or not (math.isfinite(msg.latitude) and math.isfinite(msg.longitude)):
            return
        stamp = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
        if self.gnss_lever is None:
            try:
                tf = self.tf_buffer.lookup_transform("base_link", msg.header.frame_id or "gnss_link", Time())
            except TransformException as error:
                self.get_logger().warn(f"GNSS fix without base_link -> gnss_link: {error}", throttle_duration_sec=5.0)
                return
            t = tf.transform.translation
            self.gnss_lever = np.array([t.x, t.y, t.z, 1.0])
        if self.gnss_ref is None:
            self.gnss_ref = (msg.latitude, msg.longitude)
        en = enu_of(msg.latitude, msg.longitude, *self.gnss_ref)
        variance = None
        if msg.position_covariance_type != NavSatFix.COVARIANCE_TYPE_UNKNOWN:
            variance = 0.5 * (msg.position_covariance[0] + msg.position_covariance[4])
            variance = variance if variance > 0.0 else None
        self.gnss_pending.append((stamp, en, variance))
        self.pair_gnss()

    def pair_gnss(self):
        """Pair the waiting fixes with GLIM's pose at their time. EXP_NAV_060: GLIM's pose for a fix's time is
        published after the fix arrives (scan processing lag), so pairing on arrival skipped ~60 % of the fixes
        (24 paired in the 12.5 s start block at 5 Hz); a fix now waits up to gnss_pair_wait_s for a GLIM pose at or
        after its time, then pairs with the nearest pose within 0.15 s or is skipped (silence, start)."""
        newest = self.glim_history[-1][0] if self.glim_history else None
        while self.gnss_pending:
            stamp, en, variance = self.gnss_pending[0]
            if newest is None or newest < stamp:
                if self.gnss_pending[-1][0] - stamp > self.gnss_pair_wait_s or len(self.gnss_pending) > 50:
                    self.gnss_pending.pop(0)   # no GLIM pose for this time within the wait: skip the fix
                    continue
                return                         # wait for GLIM's pose at this time
            self.gnss_pending.pop(0)
            stamps = np.array([h[0] for h in self.glim_history])
            i = int(np.argmin(np.abs(stamps - stamp)))
            if abs(stamps[i] - stamp) > 0.15:
                continue  # no GLIM pose at this time (silence, start): skip the fix
            antenna = (self.glim_history[i][1] @ self.gnss_lever)[:2]
            event = self.gnss.add(stamp, en, antenna, variance)
            if event:
                self.get_logger().warn(event)
            self.gnss_last = stamp

    def process_pending(self):
        # Never block in a callback: a waiting lookup starves /tf processing in
        # this single-threaded node. A GLIM stamp slightly newer than the latest
        # EKF transform is retried on the next timer tick instead.
        msg = self.pending
        if msg is None:
            return
        try:
            odom_tf = self.tf_buffer.lookup_transform("odom", "base_link", Time.from_msg(msg.header.stamp))
        except ExtrapolationException as error:
            age = self.get_clock().now() - Time.from_msg(msg.header.stamp)
            if age.nanoseconds > 1e9:
                self.pending = None
                self.get_logger().warn(f"dropped GLIM pose without odom -> base_link: {error}", throttle_duration_sec=5.0)
            return
        except TransformException as error:
            self.pending = None
            self.get_logger().warn(f"no odom -> base_link at GLIM stamp: {error}", throttle_duration_sec=5.0)
            return
        self.pending = None
        glim_stamp = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
        silent = self.last_glim_stamp is not None and glim_stamp - self.last_glim_stamp > self.relock_gap
        if silent:
            self.relocking = True
        self.last_glim_stamp = glim_stamp
        map_to_base = self.base_to_imu @ matrix(msg.pose.position, msg.pose.orientation) @ self.imu_to_base
        t = odom_tf.transform
        odom_to_base = matrix(t.translation, t.rotation)
        if self.degeneracy.degenerate and self.map_to_odom is not None:
            # Dead reckoning on the held map -> odom and the EKF, for a bounded distance only; beyond it no
            # /localization/pose (consumers see "localization not current" and stop with a reason).
            xy = odom_to_base[:2, 3]
            if self.dead_reckoning_from is None:
                self.dead_reckoning_from, self.dead_reckoned_m = xy.copy(), 0.0
            self.dead_reckoned_m += float(np.linalg.norm(xy - self.dead_reckoning_from))
            self.dead_reckoning_from = xy.copy()
            if self.dead_reckoned_m <= self.dead_reckoning_max_m:
                self.publish_pose(msg.header.stamp, self.map_to_odom @ odom_to_base)
            else:
                self.remember_for_gnss(glim_stamp, self.map_to_odom @ odom_to_base)
            self.get_logger().warn(
                f"GLIM degenerate: correction held, EKF dead reckoning {self.dead_reckoned_m:.1f} m"
                + ("" if self.dead_reckoned_m <= self.dead_reckoning_max_m else " (over the limit: no pose)"),
                throttle_duration_sec=5.0)
            return
        self.dead_reckoning_from = None
        if self.degeneracy.pop_recovered() and self.map_to_odom is not None:
            held = self.map_to_odom @ odom_to_base
            anchored = self.start_fix @ map_to_base if (self.anchor_to_start and self.start_fix is not None) \
                else map_to_base
            if glim_still_plausible(anchored, held, self.dead_reckoned_m, self.plausible_base_m,
                                    self.plausible_per_m, self.max_jump_rad):
                # GLIM did not run away: keep it; the rate-limited gate brings the map back onto it
                self.get_logger().warn(f"GLIM agrees with {self.dead_reckoned_m:.1f} m of dead reckoning "
                                       f"after degeneracy: kept, not re-anchored")
            else:
                # GLIM drifted while degenerate: its current pose is re-anchored where the held
                # map -> odom and the EKF put the rover (yaw and translation; gravity untouched).
                self.start_fix = start_anchor(map_to_base, held)
                self.consecutive_rejections, self.rejected_candidates, self.relocking = 0, [], False
                self.get_logger().warn("re-anchored GLIM on the EKF estimate after degeneracy")
        glim_map_to_base = map_to_base  # GLIM's own pose (before the start anchor), for re-anchoring
        if self.anchor_to_start:
            if self.start_fix is None:
                self.start_fix = start_anchor(map_to_base, odom_to_base)
                self.get_logger().info(
                    f"map anchored to the start pose: GLIM's first pose had yaw "
                    f"{math.degrees(yaw_of(map_to_base[:3, :3]) - yaw_of(odom_to_base[:3, :3])):+.2f} deg")
            map_to_base = self.start_fix @ map_to_base
        candidate = map_to_base @ np.linalg.inv(odom_to_base)
        if self.level:
            # Keep GLIM's base position and yaw, take roll/pitch from the EKF: yaw-only map -> odom
            # whose translation puts base_link where GLIM has it.
            yaw = yaw_of(candidate[:3, :3])
            c, s = math.cos(yaw), math.sin(yaw)
            level = np.eye(4)
            level[:3, :3] = [[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]]
            level[:3, 3] = map_to_base[:3, 3] - level[:3, :3] @ odom_to_base[:3, 3]
            stamp = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
            glim_z = float(level[2, 3])
            base_yaw = yaw_of(map_to_base[:3, :3])  # the rover's heading (map -> odom yaw barely moves)
            if self.last_glim_z is not None and (silent or abs(glim_z - self.last_glim_z) > self.level_z_max_step):
                self.level_z_offset += self.last_glim_z - glim_z  # a GLIM height jump, not EKF drift
            self.last_glim_z = glim_z
            new_level_z = self.level_z if self.level_z is not None else glim_z
            if self.level_z is not None and self.level_z_tau > 0.0 and self.last_glim is not None \
                    and stamp > self.last_glim[0]:
                dt = stamp - self.last_glim[0]
                dyaw = math.atan2(math.sin(base_yaw - self.last_glim[1]), math.cos(base_yaw - self.last_glim[1]))
                if abs(dyaw) / dt > self.level_z_max_yaw_rate:
                    self.last_turn = stamp
                elif stamp - self.last_turn >= self.level_z_turn_hold:
                    target = glim_z + self.level_z_offset
                    new_level_z += min(1.0, dt / self.level_z_tau) * (target - new_level_z)
            self.last_glim = (stamp, base_yaw)
            level[2, 3] = new_level_z
            candidate = level
            map_to_base = candidate @ odom_to_base

        update_moved = (float(np.linalg.norm(odom_to_base[:2, 3] - self.prev_odom_xy))
                        if self.prev_odom_xy is not None else 0.0)
        self.prev_odom_xy = odom_to_base[:2, 3].copy()
        odom_yaw = yaw_of(odom_to_base[:3, :3])
        self.gnss_hold.motion(glim_stamp, odom_to_base[:2, 3], odom_yaw)
        if self.prev_odom_yaw is not None:
            self.turned_rad += abs(math.atan2(math.sin(odom_yaw - self.prev_odom_yaw),
                                              math.cos(odom_yaw - self.prev_odom_yaw)))
        self.prev_odom_yaw = odom_yaw
        if self.map_to_odom is not None:
            delta = np.linalg.inv(self.map_to_odom) @ candidate
            jump_m = float(np.linalg.norm(delta[:3, 3]))
            jump_rad = abs(yaw_of(delta[:3, :3]))
            step_moved = (float(np.linalg.norm(odom_to_base[:2, 3] - self.accepted_odom_xy))
                          if self.accepted_odom_xy is not None else math.inf)
            too_fast = not self.relocking and (jump_m > self.rate_base_m + self.rate_per_m * step_moved
                                               or jump_rad > self.rate_yaw_rad)
            if jump_m > self.max_jump_m or jump_rad > self.max_jump_rad or too_fast:
                self.consecutive_rejections += 1
                self.rejected_candidates = (self.rejected_candidates + [candidate])[-self.accept_after:]
                moved = (float(np.linalg.norm(odom_to_base[:2, 3] - self.accepted_odom_xy))
                         if self.accepted_odom_xy is not None else math.inf)
                # plausibility is judged from the last accepted correction (slewing moves map_to_odom)
                anchor = self.accepted_map_to_odom if self.accepted_map_to_odom is not None else self.map_to_odom
                anchor_m = float(np.linalg.norm((np.linalg.inv(anchor) @ candidate)[:3, 3]))
                # Yaw must agree across the run (the EKF yaw is IMU-based, slip does not bend it); the
                # translation may drift with the odometry while the tracks slip, so it is judged by the
                # distance driven instead. Checking both against the newest candidate rejected every
                # correction on a fast downhill (track slip kept the needed one moving) and the rover
                # drove on odometry to 3 m error (EXP_TERRAIN_004 hm30).
                if self.relocking:
                    # plausible too: GLIM came back 4-9 m wrong after an outage in ika-gui-test and the
                    # re-lock accepted it (EXP_TERRAIN_004 evening); develop rejected it and held
                    settled = (self.consecutive_rejections >= self.accept_after
                               and consistent(self.rejected_candidates, self.max_jump_m, self.max_jump_rad)
                               and plausible(anchor_m, moved, self.plausible_base_m, self.plausible_per_m))
                else:
                    settled = (self.consecutive_rejections >= self.accept_after
                               and consistent(self.rejected_candidates, math.inf, self.max_jump_rad)
                               and plausible(anchor_m, moved, self.plausible_base_m, self.plausible_per_m))
                standing = False
                if not settled and not self.relocking and self.gnss_hold.still_since != self.still_accept_episode \
                        and still_settled(
                        self.gnss_hold.still_for(glim_stamp), self.still_accept_s, self.consecutive_rejections,
                        self.accept_after, self.rejected_candidates, jump_m, jump_rad, self.still_accept_spread_m,
                        self.still_accept_max_m, self.max_jump_rad):
                    settled = standing = True
                    self.still_accepted += 1
                    self.still_accept_episode = self.gnss_hold.still_since  # once per standing period
                    self.get_logger().warn(
                        f"standing still: accepting a steady map -> odom correction ({jump_m:.2f} m, "
                        f"{math.degrees(jump_rad):.1f} deg; {self.still_accepted} accepted standing)")
                if not standing and not self.relocking and turning_in_place(self.turned_rad, moved,
                                                                            self.turn_hold_rad, self.turn_hold_m):
                    # held, neither slewed nor accepted: the run of rejections continues after the turn
                    self.turn_held += 1
                    self.get_logger().warn(
                        f"holding map -> odom while turning in place ({jump_m:.2f} m, "
                        f"{math.degrees(jump_rad):.1f} deg; {self.turn_held} held)", throttle_duration_sec=2.0)
                    self.publish_pose(msg.header.stamp, self.map_to_odom @ odom_to_base)
                    return
                back = False
                if self.before_jump is not None:
                    before, before_xy = self.before_jump
                    since_m = float(np.linalg.norm(odom_to_base[:2, 3] - before_xy))
                    if since_m > self.return_window_m:
                        self.before_jump = None
                    else:
                        back = returning(before, candidate, since_m, self.plausible_base_m, self.plausible_per_m,
                                         self.max_jump_m, self.max_jump_rad)
                if not settled and self.slew_on and not self.relocking and (
                        back or (jump_m <= self.max_jump_m and jump_rad <= self.max_jump_rad
                                 and plausible(anchor_m, moved, self.plausible_base_m, self.plausible_per_m))):
                    # follow at the rate limit; the run of rejections still counts toward accepting it
                    self.map_to_odom = slew(self.map_to_odom, candidate,
                                            self.rate_base_m + self.rate_per_m * update_moved, self.rate_yaw_rad)
                    if self.level:
                        self.level_z = float(self.map_to_odom[2, 3])
                    self.slewed += 1
                    self.get_logger().warn(
                        f"slewing toward a too-fast map -> odom correction ({jump_m:.2f} m, "
                        f"{math.degrees(jump_rad):.1f} deg) at the rate limit ({self.slewed} slewed"
                        + (", back to the correction before the last jump)" if back else ")"),
                        throttle_duration_sec=2.0)
                    self.publish_pose(msg.header.stamp, self.map_to_odom @ odom_to_base)
                    return
                if not settled and self.silence_reanchor and self.anchor_to_start and reanchor_after_silence(
                        self.relocking, self.consecutive_rejections, self.accept_after, self.rejected_candidates,
                        self.max_jump_m, self.max_jump_rad, moved, self.silence_reanchor_max_m):
                    held = self.map_to_odom @ odom_to_base
                    self.start_fix = start_anchor(glim_map_to_base, held)
                    self.consecutive_rejections, self.rejected_candidates, self.relocking = 0, [], False
                    self.accepted_odom_xy = odom_to_base[:2, 3].copy()
                    self.accepted_map_to_odom = self.map_to_odom
                    self.silence_reanchored += 1
                    self.get_logger().warn(
                        f"re-anchored GLIM on the EKF estimate after a silence: GLIM came back {jump_m:.2f} m, "
                        f"{math.degrees(jump_rad):.1f} deg off in steady corrections; {moved:.1f} m dead reckoned "
                        f"({self.silence_reanchored} re-anchored)")
                    self.publish_pose(msg.header.stamp, held)
                    return
                if not settled:
                    self.rejected += 1
                    self.get_logger().warn(
                        f"rejected map -> odom correction ({jump_m:.2f} m, {math.degrees(jump_rad):.1f} deg); "
                        f"holding the last one ({self.rejected} rejected)",
                        throttle_duration_sec=2.0,
                    )
                    self.remember_for_gnss(glim_stamp, self.map_to_odom @ odom_to_base)
                    return
                self.get_logger().warn(f"accepting a persistent map -> odom correction ({jump_m:.2f} m)")
                if self.return_window_m > 0.0 and self.accepted_map_to_odom is not None:
                    self.before_jump = (self.accepted_map_to_odom, self.accepted_odom_xy.copy())
        self.consecutive_rejections = 0
        self.rejected_candidates = []
        self.relocking = False
        self.map_to_odom = candidate
        if self.level:
            self.level_z = float(candidate[2, 3])
        self.accepted_odom_xy = odom_to_base[:2, 3].copy()
        self.accepted_map_to_odom = candidate
        self.turned_rad = 0.0

        self.publish_pose(msg.header.stamp, map_to_base)

    def remember_for_gnss(self, stamp_s: float, map_to_base):
        """The bridge's map pose before the GNSS offset at stamp_s, for pairing the GNSS fixes (pair_gnss).

        EXP_NAV_065 R: GLIM lost track turning in place on the plateau under a 1.5 s scan lag; every later
        correction (16-19 m, 133-179 deg) was rejected and, as rejections published no pose, no fix was paired
        from then on. The EKF ran 3.7 m off (the rover believed it stood on the plateau's edge) and the GNSS
        offset, blind, never corrected it: every turn was zeroed by the edge and all goals failed. The held
        map -> odom x EKF pose is the pose map -> odom carries, so GNSS keeps bounding it whether GLIM's
        correction is accepted, held, rejected or absent; /localization/pose is still published only as before
        (its stamp means a current localization to the survey)."""
        if self.gnss is None or (self.glim_history and stamp_s <= self.glim_history[-1][0]):
            return
        self.glim_history = (self.glim_history + [(stamp_s, map_to_base.copy())])[-100:]
        self.pair_gnss()

    def remember_while_glim_is_silent(self):
        """Timer: with no bridge pose for gnss_pair_wait_s (GLIM silent or its poses dropped), the newest EKF
        pose on the held map -> odom is remembered for the GNSS pairing (remember_for_gnss)."""
        if self.gnss is None or self.map_to_odom is None:
            return
        try:
            tf = self.tf_buffer.lookup_transform("odom", "base_link", Time())
        except TransformException:
            return
        stamp_s = tf.header.stamp.sec + tf.header.stamp.nanosec * 1e-9
        if self.glim_history and stamp_s - self.glim_history[-1][0] < self.gnss_pair_wait_s:
            return
        self.remember_for_gnss(stamp_s, self.map_to_odom @ matrix(tf.transform.translation, tf.transform.rotation))

    def publish_pose(self, stamp, map_to_base):
        if self.gnss is not None:
            self.remember_for_gnss(stamp.sec + stamp.nanosec * 1e-9, map_to_base)
            map_to_base = map_to_base.copy()
            map_to_base[:2, 3] += self.gnss_offset
        pose = PoseWithCovarianceStamped()
        pose.header.stamp = stamp
        pose.header.frame_id = "map"
        pose.pose.pose.position.x, pose.pose.pose.position.y, pose.pose.pose.position.z = map(float, map_to_base[:3, 3])
        q = quaternion(map_to_base[:3, :3])
        pose.pose.pose.orientation.x, pose.pose.pose.orientation.y, pose.pose.pose.orientation.z, pose.pose.pose.orientation.w = q
        if self.covariance is not None:
            pose.pose.covariance = self.covariance
        self.pose_pub.publish(pose)

    def publish_tf(self):
        if self.map_to_odom is None:
            return
        tf = TransformStamped()
        tf.header.stamp = self.get_clock().now().to_msg()
        tf.header.frame_id = "map"
        tf.child_frame_id = "odom"
        map_to_odom = self.map_to_odom.copy()
        map_to_odom[:2, 3] += self.gnss_offset  # zero without GNSS
        tf.transform.translation.x, tf.transform.translation.y, tf.transform.translation.z = map(float, map_to_odom[:3, 3])
        q = quaternion(map_to_odom[:3, :3])
        tf.transform.rotation.x, tf.transform.rotation.y, tf.transform.rotation.z, tf.transform.rotation.w = q
        self.tf_broadcaster.sendTransform(tf)


def main():
    rclpy.init()
    node = LioMapBridge()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    except RuntimeError:
        # Humble rclpy can fail to take a message while the SIGINT handler tears
        # the context down; only that shutdown race is ignored.
        if rclpy.ok():
            raise
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
