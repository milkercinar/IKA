#!/usr/bin/env python3
"""Live 3D voxel map, 2D occupancy and 2.5D traversability in `map` (MVP R6, ROS 1.4.0).

Each /sensors/lidar/points scan is placed in `map` with the TF chain
map -> odom -> base_link (GLIM-corrected via lio_map_bridge) and accumulated in
a fixed voxel grid. Raw scans are used because GLIM's registration input
excludes the ground band, so its own map has no ground. Corrections applied by
GLIM later (loop closure) are not re-applied to voxels already filled; GLIM's
corrected global map stays on the private /glim_ros/map.

Evidence is counted in scans, not points: per voxel, the number of scans that
returned from it, and per cell, the number of scans that observed it at all. A
cell is an obstacle only when its obstacle band was hit in at least
min_obstacle_scans scans and in at least obstacle_scan_ratio of the scans that
observed the cell, so a transient error in a few scans is outvoted once the cell
is seen again (no permanent stains).

At a fixed rate the node publishes:
- /mapping/points: centers of voxels returned in at least min_voxel_scans scans
  (the live core 3D map, ground included);
- /mapping/map: 100 obstacle (band 0.15-1.2 m above the local ground, see
  above), 0 where the cell's own lowest return is ground, -1 where ground was
  not observed (including cells seen only from above, e.g. under a canopy);
- /mapping/traversability: 100 for obstacles, lethal slope, ground steps above
  max_step_m (drop-offs and walls) and near-view shadows (never-returned ground
  the LiDAR should have seen: a drop or hole, R16); otherwise a 0-99 cost from
  local slope and small (below obstacle band) steps; 0 under the rover's own
  past footprint when the LiDAR never saw it (the body stood there); at most 99
  (never lethal) under the current body box (the body stands there, R18); -1 unknown.
"Free" is navigation occupancy only, never a survey or safety statement.
"""

import math
import os

from nav_msgs.msg import OccupancyGrid
import numpy as np
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from rclpy.time import Time
from scipy.ndimage import distance_transform_edt, label, minimum_filter, uniform_filter
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py import point_cloud2
from std_msgs.msg import Header
from tf2_ros import Buffer, ExtrapolationException, LookupException, TransformException, TransformListener

import terrain_hazards as th

# compatibility/qos_profiles.yaml
SENSOR_STREAM = QoSProfile(
    reliability=ReliabilityPolicy.BEST_EFFORT, durability=DurabilityPolicy.VOLATILE, history=HistoryPolicy.KEEP_LAST, depth=5
)
MAP_LATCHED = QoSProfile(
    reliability=ReliabilityPolicy.RELIABLE, durability=DurabilityPolicy.TRANSIENT_LOCAL, history=HistoryPolicy.KEEP_LAST, depth=1
)


def matrix(transform):
    t, q = transform.translation, transform.rotation
    x, y, z, w = q.x, q.y, q.z, q.w
    out = np.eye(4)
    out[:3, :3] = [
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ]
    out[:3, 3] = [t.x, t.y, t.z]
    return out


class MapProjection(Node):
    def __init__(self):
        super().__init__("map_projection")

        def param(name, default):
            return self.declare_parameter(name, default).value

        self.res = param("resolution_m", 0.2)
        size = param("size_m", 60.0)
        self.z_min = param("z_min_m", -3.0)
        z_max = param("z_max_m", 5.0)
        self.z_bin = param("z_bin_m", 0.1)
        # Natural terrain (EXP_TERRAIN_NAT_002, 2026-12-12): a fixed z_min..z_max range around the start drops every
        # return of ground more than z_max_m above the start (hills summit 5.6 m up: the ground ahead was never
        # observed, became a near-view shadow and walled the rover in, EXP_TERRAIN_NAT_001). cell_column: each cell keeps
        # its own column of cell_column_span_m, starting cell_column_below_m under the lowest return of the first scan
        # that reached it. Same memory per cell; any relief. false = the fixed start-relative range.
        self.cell_column = bool(param("cell_column", False))
        self.cell_column_below = float(param("cell_column_below_m", 5.0))
        # A column fixed below a high first return (canopy, spurious far return) moves down when a later return
        # falls under it, so the ground there is not dropped for good (terrain_hazards.lower_columns).
        self.column_lowering = bool(param("cell_column_lowering", False))
        self.columns_lowered = 0
        cell_column_span = float(param("cell_column_span_m", 10.0))
        if self.cell_column:
            z_max = self.z_min + cell_column_span
        self.max_range = param("max_range_m", 25.0)
        self.max_points = param("max_points_per_scan", 20000)
        self.ground_window = max(1, int(round(param("ground_window_m", 1.0) / self.res)) | 1)
        self.wide_ground_windows = [
            max(1, int(round(size_m / self.res)) | 1) for size_m in param("wide_ground_windows_m", [5.0, 11.0])
        ]
        self.obstacle_min = param("obstacle_min_height_m", 0.15)
        self.obstacle_max = param("obstacle_max_height_m", 1.2)
        self.min_scans = param("min_obstacle_scans", 3)
        self.scan_ratio = param("obstacle_scan_ratio", 0.3)
        self.min_voxel_scans = param("min_voxel_scans", 2)
        self.max_slope = math.radians(param("max_slope_deg", 20.0))
        # Direction-blind 2.5D grid: slopes from flank_slope_deg up to the lethal max_slope_deg are passable at
        # the highest cost (99), so the planner uses them only where no gentler route exists (a ramp straight
        # up), not across a hillside (tracks slipped turning on 18-19 deg mesh flanks, EXP_TERRAIN_004). The
        # slope cost is normalised to flank_slope_deg. Default: equal to max_slope_deg (no flank band).
        self.flank_slope = math.radians(param("flank_slope_deg", math.degrees(self.max_slope)))
        if not 0.0 < self.flank_slope <= self.max_slope:
            raise RuntimeError("map_projection needs 0 < flank_slope_deg <= max_slope_deg")
        self.rough_cost = param("rough_cost", 0.3)
        self.rough_min = param("rough_min_height_m", 0.10)
        self.self_box_min = np.array(param("self_box_min", [-0.7, -0.44, -0.09]))
        self.self_box_max = np.array(param("self_box_max", [0.9, 0.44, 0.75]))
        # R16 rough terrain (ADR 2026-11-24), simulation placeholders.
        self.max_step = param("max_step_m", 0.2)
        # EXP_TERRAIN_009: a gap of at most bridge_max_gap_m between level ground (a narrow trench) is bridged at
        # bridge_cost; 0 = off (every gap is a step/shadow hazard as before).
        self.bridge_cells = int(math.floor(param("bridge_max_gap_m", 0.0) / self.res + 1e-6))
        self.bridge_cost = float(param("bridge_cost", 0.9))
        # 2026-12-04 pit-edge finding: each edge must continue outwards this far at its level (0 = no check).
        self.bridge_landing_cells = int(math.ceil(param("bridge_landing_m", 0.0) / self.res - 1e-6))
        self.shadow_r_min = param("shadow_range_min_m", 1.0)
        self.shadow_r_max = param("shadow_range_max_m", 4.0)
        self.shadow_half_fov = math.radians(param("shadow_half_fov_deg", 60.0))
        self.shadow_min_views = param("shadow_min_views", 3)
        # EXP_NAV_037: the near view counts only cells in front of the LiDAR's mount plane (its x in base_link from
        # TF, minus this value); < 0 = off (the whole sector, as before).
        self.shadow_behind_sensor = float(param("shadow_view_behind_sensor_m", -1.0))
        # EXP_NAV_039: ... only within this radius of the start pose; <= 0 = everywhere (EXP_NAV_037).
        self.shadow_behind_start_r = float(param("shadow_view_behind_sensor_start_radius_m", 0.0))
        # EXP_NAV_005 (adopted 2026-12-04): remember shadows until the cell returns or is driven (terrain_hazards.keep_shadows).
        self.shadow_memory_on = bool(param("shadow_memory", False))
        self.ground_below_base = param("ground_below_base_m", 0.12)  # base_link above the ground it stands on
        self.step_range = param("step_range_m", 6.0)
        self.ground_min_share = param("ground_min_share", 0.1)
        self.overhead_above_base = param("overhead_above_base_m", 0.5)
        self.ground_tan = math.tan(math.radians(param("ground_max_slope_deg", 40.0)))
        # NAT_008: the traversability obstacle band is measured from the lower of the slope-limited ground and a robust
        # local plane (terrain_hazards.plane_ground) over plane_ground_window_m; 0 = off (slope-limited ground only).
        plane_window_m = float(param("plane_ground_window_m", 0.0))
        self.plane_window = max(3, int(round(plane_window_m / self.res)) | 1) if plane_window_m > 0.0 else 0
        self.plane_tol = float(param("plane_ground_tolerance_m", 0.05))
        # share of the slope span (tan(slope) x cell diagonal) added to the obstacle band on traversability; 1 = R16
        self.obstacle_span_share = float(param("obstacle_span_share", 1.0))
        self.slope_cost_scale = param("slope_cost_scale", 0.5)
        self.slope_comfort = math.radians(param("slope_comfort_deg", 12.0))
        self.slope_steep_cost = param("slope_steep_cost", 0.5)
        self.slope_hysteresis = math.radians(param("slope_hysteresis_deg", 0.0))
        # EXP_TERRAIN_007 (Oğuzhan 2026-12-03): a cell turns too steep only with this many cells over the
        # lethal slope in its 3x3 neighbourhood (itself included); 1 = every cell on its own (former behaviour).
        self.steep_min_cells = int(param("steep_min_cells", 1))
        self.steep_restore_edges = bool(param("steep_restore_edges", False))  # EXP_TERRAIN_010
        # R16: cost halo around too-steep cells only (not around obstacles): turning room on a flank.
        self.steep_halo_m = param("steep_halo_m", 0.8)
        self.steep_halo_cost = param("steep_halo_cost", 0.9)
        self.climb_plane_window = param("climb_plane_window", 5)
        self.climb_max_residual = param("climb_max_residual_m", 0.1)
        self.climb_drain_steps = int(param("climb_drain_steps", 0))
        # EXP_NAV_048: ... through any strictly lower neighbour (each step <= max_step), not only the steepest.
        self.climb_drain_any_downhill = bool(param("climb_drain_any_downhill", False))
        # EXP_NAV_049: ... only within this angle of the steepest direction (180 = any lower neighbour).
        self.climb_drain_cone_deg = float(param("climb_drain_cone_deg", 180.0))
        # EXP_NAV_050: ... only for cells whose steepest drop is at least this grade (flat: steepest rule).
        self.climb_drain_min_grade_deg = float(param("climb_drain_min_grade_deg", 0.0))
        # R16 ground-contact height correction (simulation placeholders): each scan is shifted in z so
        # that the ground mapped under the body matches the track contact plane (terrain_hazards.
        # contact_offset). The pose height drifts on slopes (track slip, weak GLIM z); returns of one
        # cell seen from two heights became "obstacles" on a clean ramp (EXP_TERRAIN_003 r8-r11).
        self.contact_on = bool(param("contact_z_correction", True))
        self.contact_percentile = param("contact_percentile", 50.0)
        self.contact_min_samples = param("contact_min_samples", 12)
        self.contact_min_returns = param("contact_min_returns", 10)
        self.contact_gain = param("contact_gain", 0.3)
        self.contact_max_jump = param("contact_max_jump_m", 0.25)
        self.contact_accept_after = param("contact_accept_after", 20)  # consecutive jumps -> adopt (~2 s)
        self.contact_rejected = 0
        # R18 ground-anchored height registration (replaces the contact correction when on): each scan is
        # shifted in z by gain x the median difference between its near ground and the ground frozen per
        # cell after anchor_scans scans (terrain_hazards.anchor_residual); a difference beyond
        # anchor_max_jump_m is adopted only after contact_accept_after consecutive scans agree.
        self.anchor_on = bool(param("ground_anchor_registration", False))
        self.anchor_scans = int(param("anchor_scans", 3))
        self.anchor_min_cells = int(param("anchor_min_cells", 20))
        self.anchor_gain = float(param("anchor_gain", 0.3))
        self.anchor_max_jump = float(param("anchor_max_jump_m", 0.25))
        self.anchor_rejected = 0
        # EXP_TERRAIN_006: a scan whose anchor residual exceeds this is neither written into the map nor
        # used for new anchors (its heights are off by about the residual; a few such scans won the
        # lowest-voxel vote on the 25 deg down ramp and made it lethal). 0 = write every scan.
        self.anchor_write_max = float(param("anchor_write_max_m", 0.0))
        # EXP_NAV_076: a registered scan is written at its own measured height (z_offset minus this scan's anchor
        # residual), not at the gain-smoothed z_offset. z_offset still moves by anchor_gain. With the smoothed offset a
        # scan was written off by (1 - gain) x its residual: GLIM's height swung +0.09 / -0.06 m on the 25 deg down
        # ramp, scans up to 0.1 m off were written, the lowest return kept them and the ramp read 27-33 deg there
        # (EXP_RELEASE_011 slopes, diag076 run 5: a too-steep strip on the ramp and the rover stuck at its foot).
        self.anchor_write_aligned = bool(param("anchor_write_aligned", False))
        self.write_shift = 0.0
        self.unregistered_skipped = 0
        self.ground_band = param("ground_band_m", 0.12)  # returns this close above the near lowest: ground
        self.z_offset = 0.0
        self.base_z = 0.0  # map z of base_link at the newest placed scan (with the contact correction)
        # R18: lethal cells under the rover's current body box grown by this margin are published as the
        # highest passable cost (99): the body stands there, so nothing rigid of obstacle height does, and
        # Nav2 must be able to drive out. A grass tuft voted lethal only once it was under the hull front
        # left Spin, BackUp and the controller all in "collision" (EXP_ROBUST_004). Negative: off.
        self.clear_own_margin = float(param("clear_own_footprint_margin_m", -1.0))
        # EXP_NAV_033 (2026-12-09): the same release, kept for the whole run, at the first placed pose (where the
        # rover stood at start-up). A cell beside the start hull voted lethal while the rover waited at start
        # (body returns or the settling drop, not confirmed) later sat in the padded turning sweep: after a first
        # right turn the gate refused every turn, the ground ahead was still unobserved and the rover never left
        # (EXP_NAV_028 slopes run 2, EXP_NAV_031 pit run 3). False: off (old behaviour).
        self.clear_start_footprint = bool(param("clear_start_footprint", False))
        self.start_pose = None
        # EXP_NAV_053: free runs between standing-obstacle cells at most this wide (rows, columns, diagonals) are
        # lethal too (th.narrow_passages). NavFn plans with the inscribed circle and sent the rover into a 1.30 m tree/boulder
        # gap (1.0-1.2 m in the map) the padded body could not follow (EXP_NAV_052). 0 = off (old behaviour).
        self.narrow_passage_max_width = float(param("narrow_passage_max_width_m", 0.0))
        # ... bounded at both ends by lethal clusters (8-connected) of at least this many cells: scattered single
        # lethal cells on rough ground do not wall off the ground between them.
        self.narrow_passage_min_cells = int(param("narrow_passage_min_cluster_cells", 1))
        # EXP_NAV_054: also the straight segment between the closest cells of two such clusters whose free opening is at
        # most this wide (th.narrow_pair_segments): offset clusters no row/column/diagonal joins (mountain run 10 of
        # EXP_NAV_053). 0 = off.
        self.narrow_pair_max_width = float(param("narrow_passage_pair_max_width_m", 0.0))
        # EXP_NAV_071: an obstacle cell that is not standing (no returns in the obstacle band above its own lowest, as
        # a trunk, pillar or box side has), lies level with free observed ground beside it and has a drop (a cell more
        # than narrow_passage_edge_drop_m lower) within narrow_passage_edge_drop_radius_m does not end a closed
        # opening: the side band
        # of a ramp, plateau or pit edge, which the 2026-12-10 decision does not let bound an opening. It closed the
        # 1.2 m middle of the plateau access ramp and cut the plateau off (EXP_RELEASE_009 battery c2, diagbat).
        # Without the drop condition (EXP_NAV_069) pillar gaps on flat survey ground reopened. False: old behaviour.
        self.narrow_standing_bounds = bool(param("narrow_passage_standing_bounds", False))
        # EXP_NAV_073: the ramp surface beside a vertical side edge reads as obstacle band (its local ground is pulled
        # down by the lower ground beside it); the 3 m plateau access ramp kept ~1.2 m and the padded body touched the
        # band and stalled on the ramp (EXP_RELEASE_010 battery c1, diagbat d2). Such cells (not standing, within
        # edge_band_radius_m of a rim more than edge_band_drop_m high, continuing free ground of at least
        # edge_band_min_slope_deg within edge_band_level_m plus its slope) are ground on traversability
        # (th.edge_band_cells). The rim stays lethal. False: old behaviour. Decision 2026-12-18.
        self.edge_band_clear = bool(param("edge_band_clear", False))
        self.edge_band_drop = float(param("edge_band_drop_m", 0.5))
        self.edge_band_radius = max(0, int(round(param("edge_band_radius_m", 0.8) / self.res)))
        self.edge_band_min_tan = math.tan(math.radians(float(param("edge_band_min_slope_deg", 5.0))))
        self.edge_band_level = float(param("edge_band_level_m", 0.05))
        self.edge_band_passes = int(param("edge_band_passes", 4))
        # EXP_NAV_076: a band cell clears only where no observed neighbour differs from it by more than this (a rock
        # or box face is no ramp surface); <= 0 turns the check off. Cleared cells are ground on /mapping/map too.
        step_gate = float(param("edge_band_max_step_m", 0.0))
        self.edge_band_max_step = step_gate if step_gate > 0.0 else math.inf
        self.narrow_edge_drop_radius = max(0, int(round(param("narrow_passage_edge_drop_radius_m", 0.8) / self.res)))
        self.narrow_edge_drop = float(param("narrow_passage_edge_drop_m", 0.5))
        # EXP_NAV_023 (owner 2026-12-08): extra lethal margin around negative hazards only (th.negative_margin);
        # 0 = off (old behaviour).
        self.negative_margin = float(param("negative_hazard_margin_m", 0.0))
        # EXP_NAV_024: the margin is left out within this radius of base_link. With it everywhere (EXP_NAV_023) the
        # rover parked beside the pit after d_in_pit had margin cells inside its turning circle; Nav2 spin/backup
        # aborted ("Collision Ahead") and c_below_cliff gave up. Far edges keep the margin, so plans stay away;
        # the step/shadow cells themselves stay lethal at every distance. 0 = margin everywhere.
        self.negative_margin_release = float(param("negative_hazard_margin_release_m", 0.0))
        self.base_pose = None  # (x, y, yaw) of base_link in map at the newest placed scan
        # V1 permeable cover (EXP_VEG_001, docs/15_research/VEGETATION_TRAVERSABILITY.md), off by default.
        # A fine voxel window around the rover counts, per voxel, the scans whose rays ended in it or passed
        # through it (terrain_hazards.PermeableCover). An obstacle-band cell with no rigid surface nearby and
        # positive evidence that rays pass through it is permeable cover (tall grass): /mapping/traversability
        # gives it cover_cost instead of lethal. /mapping/map keeps the geometric obstacle. Cover is only a
        # movement permission: the ground under it is never "safe/cleared" (MINE_AWARE_AREA_SURVEY.md).
        # cover_uninspected_cost >= 0 also opens obstacle cells the window has not decided yet (seen only from
        # afar) at that cost, so the planner may approach and inspect them; < 0 keeps them lethal (as today).
        # Simulation placeholders; thin rigid stakes are not found by this rule (EXP_VEG_001).
        self.cover_cost = float(param("cover_cost", 0.8))
        self.uninspected_cost = float(param("cover_uninspected_cost", -1.0))
        # permeability is judged up to the hull top (self_box_max z): rays over a box are no evidence
        self.cover_eval_top = float(param("cover_eval_top_m", float(self.self_box_max[2])))
        self.cover_rule = dict(
            min_hits=int(param("cover_min_hits", 2)), min_ratio=float(param("cover_min_ratio", 0.8)),
            min_extent_vox=int(param("cover_min_extent_vox", 6)), halo_cells=int(param("cover_halo_cells", 2)),
            max_hit_share=float(param("cover_max_hit_share", 0.3)), min_passes=int(param("cover_min_passes", 20)),
            min_pass_scans=int(param("cover_min_pass_scans", 3)),
            min_top_m=float(param("cover_min_top_m", 0.25)))
        cover_on = bool(param("permeable_cover", False))
        cover_args = dict(window_m=float(param("cover_window_m", 16.0)), z_span_m=float(param("cover_z_span_m", 2.5)),
                          voxel_m=float(param("cover_voxel_m", 0.05)), max_range_m=float(param("cover_max_range_m", 10.0)),
                          max_rays=int(param("cover_max_rays", 4000)), recenter_m=float(param("cover_recenter_m", 3.0)))
        # every cover_scan_stride-th scan feeds the window (Orin NX budget, PLATFORM_PROFILES.md P3; ~40 ms per
        # 4000 rays on the development laptop)
        self.cover_stride = max(1, int(param("cover_scan_stride", 1)))
        self.cover_scans = 0
        self.gap_neighbours = param("gap_fill_min_neighbours", 5)
        self.gap_spread = param("gap_fill_max_spread_m", 0.25)
        rate = param("publish_rate_hz", 1.0)
        # Diagnostics only: MAP_PROJECTION_DEBUG_DIR set -> the rule layers are saved on every publish.
        self.debug_dir = os.environ.get("MAP_PROJECTION_DEBUG_DIR")
        self.debug_count = 0
        self.debug_registration = []  # (time, z_offset, residual, anchor cells) per scan, debug dumps only

        self.cells = int(round(size / self.res))
        self.origin = -size / 2.0
        self.bins = int(round((z_max - self.z_min) / self.z_bin))
        self.lowest = np.full((self.cells, self.cells), np.inf, dtype=np.float32)
        # R16: lowest return seen from within step_range_m (step/drop-off hazards use only these: a
        # small tilt error while turning moved far returns by more than max_step_m, EXP_TERRAIN_002 r4).
        self.near_lowest = np.full((self.cells, self.cells), np.inf, dtype=np.float32)
        self.voxel_scans = np.zeros((self.cells, self.cells, self.bins), dtype=np.uint16)
        self.z_ref = np.full((self.cells, self.cells), np.nan, dtype=np.float32)  # cell_column: bottom of each column
        self.cell_scans = np.zeros((self.cells, self.cells), dtype=np.uint16)
        self.in_view = np.zeros((self.cells, self.cells), dtype=np.uint16)  # scans with the cell in the near view
        self.driven = np.zeros((self.cells, self.cells), dtype=bool)       # under the body at some pose
        self.too_steep = np.zeros((self.cells, self.cells), dtype=bool)    # slope-lethal, with hysteresis
        self.shadow_memory = np.zeros((self.cells, self.cells), dtype=bool)  # EXP_NAV_005: shadow seen once
        # Mean height of near ground returns per cell (unbiased, unlike the lowest: range noise put the
        # minimum ~4 cm under the surface, and a correction chained on it would drift down).
        self.ground_sum = np.zeros((self.cells, self.cells), dtype=np.float64)
        self.ground_count = np.zeros((self.cells, self.cells), dtype=np.uint32)
        # ground-anchored registration: per cell, the sum and number of the scan grounds that formed its anchor
        self.anchor_sum = np.zeros((self.cells, self.cells), dtype=np.float64)
        self.anchor_n = np.zeros((self.cells, self.cells), dtype=np.uint8)
        self.cx, self.cy = th.cell_centres((self.cells, self.cells), self.origin, self.res)
        self.rng = np.random.default_rng(0)
        self.pending = None
        self.cover = th.PermeableCover(self.origin, self.res, self.cells, **cover_args) if cover_on else None

        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        self.map_pub = self.create_publisher(OccupancyGrid, "/mapping/map", MAP_LATCHED)
        self.trav_pub = self.create_publisher(OccupancyGrid, "/mapping/traversability", MAP_LATCHED)
        self.points_pub = self.create_publisher(PointCloud2, "/mapping/points", SENSOR_STREAM)
        self.create_subscription(PointCloud2, "/sensors/lidar/points", self.on_points, SENSOR_STREAM)
        self.create_timer(0.05, self.process_pending)
        self.create_timer(1.0 / rate, self.publish)

    def on_points(self, msg):
        self.pending = msg  # only the newest scan is worth projecting
        self.process_pending()

    def process_pending(self):
        # Never block in a callback (see lio_map_bridge): a scan newer than the
        # latest map -> base_link transform is retried on the next tick.
        msg = self.pending
        if msg is None:
            return
        try:
            tf = self.tf_buffer.lookup_transform("map", msg.header.frame_id, Time.from_msg(msg.header.stamp))
            base_tf = self.tf_buffer.lookup_transform("base_link", msg.header.frame_id, Time.from_msg(msg.header.stamp))
        except ExtrapolationException:
            if (self.get_clock().now() - Time.from_msg(msg.header.stamp)).nanoseconds > 1e9:
                self.pending = None
            return
        except LookupException:
            # `map` exists only after GLIM's first pose (lio_map_bridge); until
            # then scans are dropped quietly.
            self.pending = None
            return
        except TransformException as error:
            self.pending = None
            self.get_logger().warn(f"scan not placed in map: {error}", throttle_duration_sec=5.0)
            return
        self.pending = None
        self.insert(msg, matrix(tf.transform), matrix(base_tf.transform))

    def insert(self, msg, map_from_sensor, base_from_sensor):
        points = point_cloud2.read_points(msg, field_names=("x", "y", "z"), skip_nans=True)
        xyz = np.stack([points["x"], points["y"], points["z"]], axis=1).astype(np.float64)
        xyz = xyz[np.isfinite(xyz).all(axis=1)]
        if len(xyz) > self.max_points:
            xyz = xyz[self.rng.choice(len(xyz), self.max_points, replace=False)]
        map_from_base = map_from_sensor @ np.linalg.inv(base_from_sensor)
        bx, by, byaw = map_from_base[0, 3], map_from_base[1, 3], th.yaw_of(map_from_base[:3, :3])
        if self.contact_on:
            ok = self.ground_count >= self.contact_min_returns
            mean = self.ground_sum / np.maximum(self.ground_count, 1)
            measured = th.contact_offset(mean, ok, self.origin, self.res, map_from_base, self.self_box_min[:2],
                                         self.self_box_max[:2], self.ground_below_base, self.contact_percentile,
                                         self.contact_min_samples)
            if measured is not None:
                if abs(measured - self.z_offset) <= self.contact_max_jump:
                    self.contact_rejected = 0
                    self.z_offset += self.contact_gain * (measured - self.z_offset)
                else:
                    # A lasting disagreement is a real height jump of the pose, not an outlier.
                    self.contact_rejected += 1
                    if self.contact_rejected >= self.contact_accept_after:
                        self.get_logger().warn(f"ground-contact height offset jumped {self.z_offset:.2f} -> "
                                               f"{measured:.2f} m (adopted after {self.contact_rejected} scans)")
                        self.z_offset, self.contact_rejected = measured, 0
        self.base_z = float(map_from_base[2, 3]) + self.z_offset
        self.base_pose = (bx, by, byaw)
        if self.start_pose is None:
            self.start_pose = self.base_pose
        min_forward = (float(base_from_sensor[0, 3]) - self.shadow_behind_sensor
                       if self.shadow_behind_sensor >= 0.0 else None)
        only_near = ((self.start_pose[0], self.start_pose[1], self.shadow_behind_start_r)
                     if min_forward is not None and self.shadow_behind_start_r > 0.0 else None)
        view = th.view_sector(self.cx, self.cy, bx, by, byaw, self.shadow_r_min, self.shadow_r_max, self.shadow_half_fov,
                              min_forward, only_near)
        self.in_view[view] = np.minimum(self.in_view[view].astype(np.int32) + 1, 65000)
        self.driven |= th.footprint_cells(self.cx, self.cy, bx, by, byaw, self.self_box_min[:2], self.self_box_max[:2])
        in_base = xyz @ base_from_sensor[:3, :3].T + base_from_sensor[:3, 3]
        own_body = np.all((in_base >= self.self_box_min) & (in_base <= self.self_box_max), axis=1)
        near = np.hypot(in_base[:, 0], in_base[:, 1]) <= self.max_range
        kept = ~own_body & near
        xyz = xyz[kept]
        close = np.hypot(in_base[kept, 0], in_base[kept, 1]) <= self.step_range
        in_map = xyz @ map_from_sensor[:3, :3].T + map_from_sensor[:3, 3]
        self.write_shift = 0.0
        if self.anchor_on and not self.register_height(in_map[close]):
            self.unregistered_skipped += 1
            self.get_logger().warn(f"scan not written: its height disagrees with the ground anchors by more than "
                                   f"{self.anchor_write_max:.2f} m ({self.unregistered_skipped} skipped so far)",
                                   throttle_duration_sec=5.0)
            return
        in_map[:, 2] += self.z_offset + self.write_shift
        if self.cover is not None:
            self.cover_scans += 1
            if self.cover_scans % self.cover_stride == 0:
                sensor = map_from_sensor[:3, 3] + np.array([0.0, 0.0, self.z_offset + self.write_shift])
                self.cover.add_scan(sensor, in_map, (bx, by, self.base_z))

        ix = np.floor((in_map[:, 0] - self.origin) / self.res).astype(int)
        iy = np.floor((in_map[:, 1] - self.origin) / self.res).astype(int)
        if self.cell_column:
            inside = (ix >= 0) & (ix < self.cells) & (iy >= 0) & (iy < self.cells)
            if self.column_lowering:
                self.columns_lowered += th.lower_columns(self.z_ref, self.voxel_scans, iy[inside], ix[inside],
                                                         in_map[inside, 2], self.cell_column_below, self.z_bin)
            th.anchor_columns(self.z_ref, iy[inside], ix[inside], in_map[inside, 2], self.cell_column_below, self.z_bin)
            base = np.full(len(ix), np.nan)
            base[inside] = self.z_ref[iy[inside], ix[inside]]
            iz = np.floor((in_map[:, 2] - np.nan_to_num(base, nan=np.inf)) / self.z_bin).astype(int)
        else:
            iz = np.floor((in_map[:, 2] - self.z_min) / self.z_bin).astype(int)
        keep = (ix >= 0) & (ix < self.cells) & (iy >= 0) & (iy < self.cells) & (iz >= 0) & (iz < self.bins)
        ix, iy, iz, z = ix[keep], iy[keep], iz[keep], in_map[keep, 2].astype(np.float32)
        np.minimum.at(self.lowest, (iy, ix), z)
        close = close[keep]
        np.minimum.at(self.near_lowest, (iy[close], ix[close]), z[close])
        ground = close & (z <= self.near_lowest[iy, ix] + self.ground_band)
        np.add.at(self.ground_sum, (iy[ground], ix[ground]), z[ground].astype(np.float64))
        np.add.at(self.ground_count, (iy[ground], ix[ground]), 1)
        # One count per scan for each voxel and each cell it touched.
        voxels = np.unique((iy * self.cells + ix) * self.bins + iz)
        cells = np.unique(voxels // self.bins)
        flat_voxels, flat_cells = self.voxel_scans.reshape(-1), self.cell_scans.reshape(-1)
        flat_voxels[voxels] = np.minimum(flat_voxels[voxels].astype(np.int32) + 1, 65000)
        flat_cells[cells] = np.minimum(flat_cells[cells].astype(np.int32) + 1, 65000)

    def register_height(self, near_map):
        """Ground-anchored height registration (R18): moves z_offset so this scan's near ground (in map,
        before the offset) meets the frozen anchors, then feeds the cells not frozen yet. False when the
        scan's residual exceeds anchor_write_max_m: it must not be written and feeds no anchors."""
        shifted = near_map.copy()
        shifted[:, 2] += self.z_offset
        ids, ground = th.scan_ground(shifted, self.origin, self.res, self.cells, self.ground_band)
        residual, used, fresh = th.anchor_residual(ids, ground, self.anchor_sum, self.anchor_n,
                                                   self.anchor_scans, self.anchor_min_cells)
        step = 0.0
        if residual is not None:
            if abs(residual) <= self.anchor_max_jump:
                self.anchor_rejected = 0
                step = -self.anchor_gain * residual
            else:
                # a lasting disagreement is a real height jump of the pose, not an outlier
                self.anchor_rejected += 1
                if self.anchor_rejected >= self.contact_accept_after:
                    self.get_logger().warn(f"ground-anchored height offset jumped by {-residual:+.2f} m "
                                           f"(adopted after {self.anchor_rejected} scans, {used} cells)")
                    step, self.anchor_rejected = -residual, 0
        self.z_offset += step
        if self.anchor_write_aligned and residual is not None and abs(residual) <= self.anchor_max_jump:
            self.write_shift = -residual - step  # written at z_offset - residual (before this step)
        if self.debug_dir:
            self.debug_registration.append((self.get_clock().now().nanoseconds * 1e-9, self.z_offset,
                                            np.nan if residual is None else residual, used))
        if self.anchor_write_max > 0 and residual is not None and abs(residual) > self.anchor_write_max:
            return False
        flat_sum, flat_n = self.anchor_sum.reshape(-1), self.anchor_n.reshape(-1)
        flat_sum[ids[fresh]] += ground[fresh] + step + self.write_shift
        flat_n[ids[fresh]] += 1
        return True

    def band_scans(self, ground, low_m, high_m):
        """Per cell, the most scans any voxel returned in [low_m, high_m) above the local ground."""
        bottom = self.column_base()[:, :, None] + np.arange(self.bins)[None, None, :] * self.z_bin
        height = bottom - np.nan_to_num(ground, nan=np.inf)[:, :, None]
        low = np.asarray(low_m, dtype=float)
        low = low[:, :, None] if low.ndim == 2 else low
        return np.where((height >= low) & (height < high_m), self.voxel_scans, 0).max(axis=2)

    def column_base(self):
        """Per cell, the bottom of its voxel column (map z): the start-relative z_min, or each cell's own (cell_column;
        cells never reached keep z_min, they have no voxels)."""
        if not self.cell_column:
            return np.full((self.cells, self.cells), self.z_min, dtype=np.float32)
        return np.where(np.isfinite(self.z_ref), self.z_ref, self.z_min).astype(np.float32)

    def confirmed(self, scans):
        return (scans >= self.min_scans) & (scans >= self.scan_ratio * self.cell_scans)

    def grids(self):
        # Unobserved cells hold +inf; inf - inf comparisons simply stay False.
        with np.errstate(invalid="ignore"):
            return self._grids()

    def _grids(self):
        observed = np.isfinite(self.lowest)
        # R16: the ground surface is voted (lowest voxel seen in enough scans), not the raw minimum.
        lowest = th.voted_lowest(self.voxel_scans, self.cell_scans, self.column_base(), self.z_bin, self.min_voxel_scans,
                                 self.ground_min_share, self.lowest)
        # EXP_TERRAIN_009: narrow gaps the tracks span become ground at the level of their edges before anything
        # else, so neither their edges (steps, an obstacle band measured from the gap floor) nor their interior
        # (shadow, slope) is lethal; they get bridge_cost below.
        # Ends seen from close by and below a canopy; the gap floor deeper than the rover's own ground (not the
        # ground between two boulders); never-returned gap cells only where the near view looked (shadows).
        rover_ground = self.base_z - self.ground_below_base
        bridged, lowest = th.bridge_narrow_gaps(lowest, observed, self.bridge_cells, self.max_step,
                                                end_ok=np.isfinite(self.near_lowest),
                                                unseen_ok=(self.in_view >= self.shadow_min_views) & ~self.driven,
                                                end_max=self.base_z + self.overhead_above_base,
                                                floor_max=rover_ground - self.max_step,
                                                landing_cells=self.bridge_landing_cells)
        observed = observed | bridged
        # Local ground is the lowest return in a small window. Where that is more
        # than the obstacle band above the lowest return in a wider window, the
        # small window saw only overhead returns (e.g. under a canopy), so the
        # wider window's ground is used. The widest window still reaches observed
        # ground at the edge of the scanned area, where nearby cells lie beyond
        # the range limit. Real slopes (the ramp) stay local.
        # R16: only a surface clearly above the rover can be such an overhead (a canopy). The rover's
        # own level is ground: on a plateau that sees the lower ground past its edges and through a
        # pit, the plateau top was taken for a canopy and its cells became obstacles/unknown
        # (EXP_TERRAIN_002 r6: obstacle cells 26 -> 6 556 once the lower ground was seen).
        wides = [minimum_filter(lowest, size=window, mode="nearest") for window in self.wide_ground_windows]
        # R16: a surface reachable from the wide-window ground by slopes up to ground_max_slope_deg is
        # a hillside, not a canopy (EXP_TERRAIN_004 r1: the flanks above the rover were taken for
        # canopy and became obstacles/unknown). Only for the traversability classification.
        wide_slopes = [th.slope_limited_envelope(lowest, window // 2, self.res, self.ground_tan)
                       for window in self.wide_ground_windows]

        # R16: on a slope one cell already spans tan(slope) x its diagonal in height, and its ground
        # (lowest return) sits under the surface by the range noise; measured from there the upper side
        # of a clean 17 deg hillside reached the obstacle band (EXP_TERRAIN_004: a single cell in front
        # of the rover stopped it, then GLIM lost track while it turned in place on the slope). The band
        # starts that much higher on traversability; flat ground is unchanged.
        finite = np.where(observed & np.isfinite(lowest), lowest, 0.0)
        w0 = uniform_filter(observed.astype(float), size=self.ground_window, mode="nearest")
        m0 = uniform_filter(finite, size=self.ground_window, mode="nearest")
        s0 = np.where(w0 > 0.2, m0 / np.maximum(w0, 1e-6), np.nan)
        g0y, g0x = np.gradient(s0, self.res)
        span = np.clip(np.nan_to_num(np.hypot(g0x, g0y)), 0.0, self.ground_tan) * self.res * math.sqrt(2.0)

        def classify(ground, slope_aware=False):
            above_rover = ground > self.base_z + self.overhead_above_base
            for wide, wide_slope in zip(wides, wide_slopes):
                reference = wide_slope if slope_aware else wide
                ground = np.where((ground - reference > self.obstacle_max) & above_rover, wide, ground)
            ground = np.where(np.isfinite(ground), ground, np.nan)
            low = self.obstacle_min + self.obstacle_span_share * span if slope_aware else self.obstacle_min
            band_ground = ground
            if slope_aware and self.plane_window:
                # NAT_008: a stone wider than a cell is its own slope-limited ground; the plane stays under it
                band_ground = np.fmin(ground, th.plane_ground(np.where(observed, lowest, np.nan), self.plane_window,
                                                              self.res, self.plane_tol))
            obstacle = self.confirmed(self.band_scans(band_ground, low, self.obstacle_max)) & observed
            # A cell is free only where its own lowest return is ground; cells seen
            # only from above (under a canopy) stay unknown, never free.
            seen = observed & (lowest - np.nan_to_num(ground, nan=np.inf) < self.obstacle_min) & ~obstacle
            return ground, obstacle, seen

        # /mapping/map keeps the R6 definition (band above the plain window minimum): a ramp or a
        # hillside shows there as obstacle. /mapping/traversability measures the band from a
        # slope-limited ground (R16, EXP_TERRAIN_003): surfaces up to ground_max_slope_deg are their
        # own ground and are judged by slope cost and step hazards instead.
        _, obstacle_map, seen_map = classify(minimum_filter(lowest, size=self.ground_window, mode="nearest"))
        occupancy = np.full(self.lowest.shape, -1, dtype=np.int8)
        occupancy[seen_map] = 0
        occupancy[obstacle_map] = 100

        ground, obstacle, ground_seen = classify(
            th.slope_limited_ground(lowest, self.ground_window, self.res, self.ground_tan), slope_aware=True)
        rough = self.confirmed(self.band_scans(ground, self.rough_min, self.obstacle_min))

        # R16: single unobserved cells between LiDAR rings take their neighbours' ground
        # (traversability only; /mapping/map keeps them unknown). Wide holes keep their interior.
        gap, lowest = th.fill_gaps(lowest, ground_seen, self.gap_neighbours, self.gap_spread)
        ground_seen = ground_seen | gap
        # Ground slope over the local ground window (a nan-aware mean of the
        # ground cells), so cm-scale clods do not read as slope; repeated small
        # steps below the obstacle band add a fixed roughness cost.
        weight = uniform_filter(ground_seen.astype(float), size=self.ground_window, mode="nearest")
        mean = uniform_filter(np.where(ground_seen, lowest, 0.0), size=self.ground_window, mode="nearest")
        smooth = np.where(weight > 0.2, mean / np.maximum(weight, 1e-6), np.nan)
        gy, gx = np.gradient(smooth, self.res)
        slope = np.arctan(np.hypot(np.nan_to_num(gx), np.nan_to_num(gy)))
        edge_band = np.zeros(obstacle.shape, dtype=bool)
        if self.edge_band_clear:
            # EXP_NAV_073: the ramp surface beside a vertical edge is ground (see __init__).
            standing_e = self.confirmed(self.band_scans(np.where(np.isfinite(lowest), lowest, np.nan),
                                                        self.obstacle_min + span, self.obstacle_max))
            tan_slope = np.tan(slope)
            edge_band = th.edge_band_cells(lowest, obstacle & ~standing_e, ground_seen & (tan_slope >= self.edge_band_min_tan),
                                           tan_slope, self.res, self.edge_band_drop, self.edge_band_radius,
                                           self.edge_band_passes, self.edge_band_level, self.edge_band_max_step)
            obstacle = obstacle & ~edge_band
            ground_seen = ground_seen | edge_band
            if edge_band.any():
                # EXP_NAV_074: their own slope spans the drop beside them and made them too steep at the ramp crest
                # (diagbat2 d2: the band turned from obstacle to too-steep); they take the ramp's slope, the least of
                # the true ground cells within one ground window.
                ramp_slope = minimum_filter(np.where(ground_seen & ~edge_band, slope, np.inf), size=self.ground_window,
                                            mode="nearest")
                slope = np.where(edge_band & np.isfinite(ramp_slope), ramp_slope, slope)
        # R16: the slope cost is scaled below 1 (lethal stays at max_slope): at full scale a 15 deg ramp
        # cost more than a few unknown cells and the planner went round it into an unseen wall
        # (EXP_TERRAIN_003 r3).
        # R16: above slope_comfort_deg the cost rises by up to slope_steep_cost more towards the lethal
        # slope; linear alone priced an 18 deg flank barely above a 12 deg corridor and the planner
        # drove straight up the flank, then could not turn there (EXP_TERRAIN_004).
        # 2026-12-03: normalised to flank_slope_deg (the former lethal slope), so the cost below it is unchanged and
        # every cell from the flank slope up to the lethal slope costs 99.
        steep = np.clip((slope - self.slope_comfort) / max(self.flank_slope - self.slope_comfort, 1e-6), 0.0, 1.0)
        cost = np.maximum(self.slope_cost_scale * slope / self.flank_slope + self.slope_steep_cost * steep,
                          self.rough_cost * rough)
        traversability = np.full(self.lowest.shape, -1, dtype=np.int8)
        traversability[ground_seen] = np.clip(np.round(cost[ground_seen] * 99), 0, 99).astype(np.int8)
        # R16: a cell becomes too steep at max_slope and is cleared only below max_slope - hysteresis.
        # Near the limit the estimate wobbles by ~1 deg; the lethal band of a 19-21 deg flank opened and
        # closed, the planner kept aiming for the gap and the rover returned to the same pocket for
        # 20 min (EXP_TERRAIN_004 hm11/hm12).
        self.too_steep |= th.supported_steep(ground_seen & (slope >= self.max_slope), self.steep_min_cells,
                                             self.steep_restore_edges)
        self.too_steep &= ~(ground_seen & (slope < self.max_slope - self.slope_hysteresis))
        traversability[self.too_steep & ground_seen] = 100
        # R16: the planner kept the rover's centre an inscribed radius from lethal slope cells and drove it
        # into pockets on a mountain flank where it could not turn (EXP_TERRAIN_004); a global inflation
        # radius of 1.5 m fixed that but also kept survey routes off boxes and pillars (pillar `partial`).
        # Only too-steep ground gets the halo: cost rises to steep_halo_cost within steep_halo_m.
        # 2026-12-03: flank-band ground (flank_slope_deg and steeper) gets it too, as when that was lethal.
        steep = (self.too_steep | (slope >= self.flank_slope)) & ground_seen
        if steep.any() and self.steep_halo_m > 0.0:
            dist = distance_transform_edt(~steep) * self.res
            halo = ground_seen & ~steep & (dist < self.steep_halo_m)
            ramp = np.round(99 * self.steep_halo_cost * (1.0 - 0.5 * dist[halo] / self.steep_halo_m))
            traversability[halo] = np.maximum(traversability[halo], ramp.astype(np.int8))
        # R16: never-seen ground under the past footprint is drivable (the body stood
        # there); sharp ground steps and near-view shadows are negative/edge hazards.
        traversability[self.driven & ~observed] = 0
        near_seen = ground_seen & np.isfinite(self.near_lowest)  # seen from within step_range_m
        step = th.step_hazard(lowest, near_seen, self.max_step)
        low_edge = ground_seen & (lowest <= self.base_z - self.ground_below_base + self.max_step)
        shadow = th.shadow_hazard(observed | gap, self.in_view, self.driven, self.shadow_min_views, low_edge)
        if self.shadow_memory_on:
            shadow, self.shadow_memory = th.keep_shadows(shadow, self.shadow_memory, observed | gap, self.driven)
        traversability[step] = 100
        traversability[shadow] = 100
        neg_margin = th.negative_margin(step, shadow, lowest, ground_seen, self.base_z - self.ground_below_base,
                                        self.max_step, self.res, self.negative_margin) & ~self.driven
        if self.negative_margin_release > 0.0 and self.base_pose is not None and neg_margin.any():
            neg_margin &= np.hypot(self.cx - self.base_pose[0], self.cy - self.base_pose[1]) > self.negative_margin_release
        traversability[neg_margin] = 100
        bridge = bridged & (traversability >= 0) & (traversability < 100)
        traversability[bridge] = np.maximum(traversability[bridge], int(round(99 * self.bridge_cost)))
        traversability[obstacle] = 100
        # A /mapping/map obstacle stays lethal unless it is slope-explained ground connected to observed
        # ground (a ramp or hillside); the flat top of a box is surrounded by its edges and stays lethal.
        smooth_surface = th.neighbour_max_abs_diff(lowest, observed) <= self.max_step
        # ... and planar at the footprint scale: a rounded rock is smooth cell to cell but no slope.
        candidate = obstacle_map & ~obstacle & smooth_surface
        planar = th.plane_residual(lowest, observed | gap, self.climb_plane_window, self.res,
                                   where=candidate) <= self.climb_max_residual
        # ... and the cell's returns lie on its own surface: confirmed returns more than the obstacle
        # band above the cell's own lowest mean something stands in it (a rock edge beside flat ground
        # was cleared as "slope": test_sim_mapping recall 0.75-0.79).
        standing = self.confirmed(self.band_scans(np.where(np.isfinite(lowest), lowest, np.nan),
                                                  self.obstacle_min + span, self.obstacle_max))
        explained = candidate & planar & ~standing
        components, _ = label(explained | seen_map)
        connected = np.isin(components, np.unique(components[seen_map & (components > 0)]))
        climbable = explained & connected
        if self.climb_drain_steps > 0:
            # EXP_NAV_042: ... and its way down reaches observed ground (a ramp or hillside does; the far wall of a
            # trench end seen at a grazing angle runs down into the trench).
            climbable = th.drains_to_ground(lowest, climbable, seen_map, self.max_step, self.climb_drain_steps,
                                            self.climb_drain_any_downhill, self.climb_drain_cone_deg,
                                            self.climb_drain_min_grade_deg, self.res)
        traversability[obstacle_map & ~climbable & ~edge_band] = 100
        # /mapping/map follows: a climbable slope is ground there too, so every mapped obstacle is lethal.
        occupancy[climbable] = 0
        # ... and so is a cleared ramp edge band (EXP_NAV_076; EXP_RELEASE_011 test_sim_mapping found mapped
        # obstacles that were not lethal).
        occupancy[edge_band & obstacle_map] = 0
        cover_state = None
        if self.cover is not None:
            # Only cells made lethal by the obstacle band can open; steps, shadows and steep slopes stay lethal.
            band_lethal = (obstacle | (obstacle_map & ~climbable)) & ~step & ~shadow & ~(self.too_steep & ground_seen)
            cover_state = self.cover.classify(ground, self.obstacle_min, self.obstacle_max, self.cover_eval_top,
                                              **self.cover_rule)
            traversability[band_lethal & (cover_state == th.PermeableCover.COVER)] = int(round(99 * self.cover_cost))
            if self.uninspected_cost >= 0.0:
                pending = (cover_state == th.PermeableCover.UNSEEN) | (cover_state == th.PermeableCover.UNDECIDED)
                traversability[band_lethal & pending] = int(round(99 * self.uninspected_cost))
        bounds = None
        if self.narrow_standing_bounds:
            # EXP_NAV_071: a non-standing band cell level with free observed ground beside it and near a drop (the
            # side band of a ramp, plateau or pit edge) does not bound.
            free = ground_seen & (traversability >= 0) & (traversability < 100)
            edge_band = (~standing & th.level_with_free_ground(lowest, free, self.obstacle_min)
                         & th.near_drop(lowest, self.narrow_edge_drop_radius, self.narrow_edge_drop))
            bounds = ~edge_band
        if self.narrow_passage_max_width > 0.0:
            # EXP_NAV_053: an opening the padded body cannot follow is closed before the planner aims for it.
            # Observed ground only; ground the body has stood on stays open (it fits there). Only standing obstacles
            # (obstacle band, still lethal) bound an opening: ramp edges, shadows and pit margins do not, the slopes
            # ramp corridor narrows to 1.2 m between them and the rover drives it (EXP_NAV_053 offline check).
            narrow = th.narrow_passages(obstacle & (traversability >= 100), self.res, self.narrow_passage_max_width,
                                        self.narrow_passage_min_cells, bound=bounds)
            traversability[narrow & (traversability >= 0) & ~self.driven] = 100
        if self.narrow_pair_max_width > 0.0:
            # EXP_NAV_054: the same closure between offset clusters (closest-cell segment), same bounds and exceptions.
            pair = th.narrow_pair_segments(obstacle & (traversability >= 100), self.res, self.narrow_pair_max_width,
                                           self.narrow_passage_min_cells, bound=bounds)
            traversability[pair & (traversability >= 0) & ~self.driven] = 100
        if self.clear_own_margin >= 0.0 and self.base_pose is not None:
            th.release_own_footprint(traversability, self.cx, self.cy, self.base_pose, self.self_box_min[:2],
                                     self.self_box_max[:2], self.clear_own_margin)
            if self.clear_start_footprint and self.start_pose is not None:
                th.release_own_footprint(traversability, self.cx, self.cy, self.start_pose, self.self_box_min[:2],
                                         self.self_box_max[:2], self.clear_own_margin)
        if self.debug_dir:
            self.debug_count += 1
            np.savez_compressed(os.path.join(self.debug_dir, f"layers_{self.debug_count:04d}.npz"),
                                lowest=self.lowest, near_lowest=self.near_lowest, ground=ground,
                                ground_seen=ground_seen, gap=gap, obstacle=obstacle, rough=rough,
                                slope_cost=np.where(slope >= self.max_slope, 1.0, cost), step=step, shadow=shadow, driven=self.driven,
                                in_view=self.in_view, cell_scans=self.cell_scans,
                                info=np.array([self.res, self.origin, self.z_min, self.z_bin, self.base_z]),
                                obstacle_map=obstacle_map, seen_map=seen_map, traversability=traversability,
                                slope_deg=np.degrees(slope), climbable=climbable, too_steep=self.too_steep,
                                z_offset=np.array(self.z_offset), base_pose=np.array(self.base_pose or (0.0, 0.0, 0.0)),
                                **({"cover_state": cover_state} if cover_state is not None else {}),
                                bridged=bridged, z_ref=self.z_ref, columns_lowered=self.columns_lowered,
                                registration=np.array(self.debug_registration, dtype=np.float64).reshape(-1, 4),
                                **({"voxel_scans": self.voxel_scans} if self.debug_count % 20 == 0 else {}))
        return occupancy, traversability

    def message(self, data, stamp=None):
        grid = OccupancyGrid()
        grid.header.stamp = stamp if stamp is not None else self.get_clock().now().to_msg()
        grid.header.frame_id = "map"
        grid.info.resolution = float(self.res)
        grid.info.width = grid.info.height = self.cells
        grid.info.origin.position.x = grid.info.origin.position.y = float(self.origin)
        grid.info.origin.orientation.w = 1.0
        grid.data = data.ravel().tolist()
        return grid

    def voxel_cloud(self):
        iy, ix, iz = np.nonzero(self.voxel_scans >= self.min_voxel_scans)
        xyz = np.stack(
            [
                self.origin + (ix + 0.5) * self.res,
                self.origin + (iy + 0.5) * self.res,
                self.column_base()[iy, ix] + (iz + 0.5) * self.z_bin,
            ],
            axis=1,
        ).astype(np.float32)
        header = Header(stamp=self.get_clock().now().to_msg(), frame_id="map")
        return point_cloud2.create_cloud_xyz32(header, xyz)

    def publish(self):
        if not np.isfinite(self.lowest).any():
            return
        occupancy, traversability = self.grids()
        # Both grids of one cycle carry one stamp, so a consumer can pair them (EXP_NAV_011/012: test_sim_mapping
        # test_6 compared /mapping/map and /mapping/traversability from different cycles).
        stamp = self.get_clock().now().to_msg()
        self.map_pub.publish(self.message(occupancy, stamp))
        self.trav_pub.publish(self.message(traversability, stamp))
        self.points_pub.publish(self.voxel_cloud())


def main():
    rclpy.init()
    node = MapProjection()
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
