"""Rough-terrain hazards on the 2.5D grid (MVP R16, ADR 2026-11-24 "R16 Zorlu Arazi Kapsamı").

Pure numpy helpers used by map_projection.py; no ROS imports (unit-tested on their own).

- step_hazard: a cell whose ground differs from an 8-neighbour's ground by more than
  max_step_m. Both sides of the edge are marked: the upper side is a drop-off
  (cliff, pit rim, stairwell edge), the lower side the foot of a wall/curb.
  The slope cost alone missed sharp edges: it is computed over a 1 m smoothed
  window, so a 0.3 m drop read as ~17 deg, below the 20 deg placeholder.
- view_sector: cells a forward-looking LiDAR at a pose should see ground in (an
  annulus sector in front of base_link). Counted over scans by the caller.
- shadow_hazard: a cell inside that near view for several scans that still has no
  return at all: the ground there is lower than the sensor can see (a drop or
  hole), or occluded. Treated as not traversable (a negative obstacle); a cell
  seen later is no longer a shadow. Far unknown ground stays unknown (plannable).
- footprint_cells: cells under the rover's body box at a pose ("driven"): the
  body stood there, so the ground is physically traversable even if the
  dome-forward LiDAR never saw it (start pose, under the body).

All values are simulation placeholders until vehicle data exists.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.ndimage import binary_dilation, correlate1d, minimum_filter


def anchor_columns(z_ref: np.ndarray, iy: np.ndarray, ix: np.ndarray, z: np.ndarray, below_m: float,
                   z_bin: float) -> None:
    """Fix the voxel column of every cell this scan reaches for the first time (z_ref NaN): its bottom is below_m under
    the scan's lowest return in the cell, on the z_bin grid. Columns already fixed never move (their voxels stay)."""
    if len(z) == 0:
        return
    rows, cols = z_ref.shape
    flat = iy.astype(np.int64) * cols + ix
    new = np.isnan(z_ref.reshape(-1)[flat])
    if not new.any():
        return
    low = np.full(rows * cols, np.inf)
    np.minimum.at(low, flat[new], z[new])
    cells = np.unique(flat[new])
    z_ref.reshape(-1)[cells] = np.floor((low[cells] - below_m) / z_bin) * z_bin


def lower_columns(z_ref: np.ndarray, voxel_scans: np.ndarray, iy: np.ndarray, ix: np.ndarray, z: np.ndarray,
                  below_m: float, z_bin: float) -> int:
    """Move down every fixed column that this scan reaches below its bottom (a return under z_ref), so that the return
    and below_m under it fit, and shift the column's voxel counts up by the same number of bins (counts pushed past
    the top are dropped). Returns the number of columns moved.

    A column is fixed below the first return seen in its cell. When that return was high (a canopy, a far spurious
    return), the real ground lay under the column: every later ground return fell outside and was dropped, so the
    cell stayed unobserved for good and the map gate stopped the rover in front of it (EXP_TERRAIN_NAT_008 hills 1:
    43 cells anchored 12 m above the ground). Uses the cells' own lowest return in this scan, on the z_bin grid."""
    if len(z) == 0:
        return 0
    rows, cols, bins = voxel_scans.shape
    flat = iy.astype(np.int64) * cols + ix
    ref = z_ref.reshape(-1)[flat]
    under = np.isfinite(ref) & (z < ref)
    if not under.any():
        return 0
    low = np.full(rows * cols, np.inf)
    np.minimum.at(low, flat[under], z[under])
    cells = np.unique(flat[under])
    old = z_ref.reshape(-1)[cells].astype(float)
    new = np.floor((low[cells] - below_m) / z_bin) * z_bin
    shift = np.rint((old - new) / z_bin).astype(np.int64)
    flat_vs = voxel_scans.reshape(rows * cols, bins)
    for cell, k in zip(cells, shift):
        column = flat_vs[cell]
        if k >= bins:
            column[:] = 0
        elif k > 0:
            column[k:] = column[:bins - k].copy()
            column[:k] = 0
    z_ref.reshape(-1)[cells] = new
    return int(len(cells))


def voted_lowest(voxel_scans: np.ndarray, cell_scans: np.ndarray, z_min, z_bin: float,
                 min_scans: int, min_share: float, raw_lowest: np.ndarray) -> np.ndarray:
    """Per cell, the bottom of the lowest voxel returned in at least min_scans scans and in at least
    min_share of the scans that observed the cell (z_min: the column bottom, one value or one per cell); the raw
    lowest return where no voxel qualifies
    (sparse far cells stay observed). A single low outlier no longer becomes the ground: it had put
    the plateau top 0.2 m above its "ground" and made it an obstacle (EXP_TERRAIN_002 r7/r8)."""
    need = np.maximum(min_scans, min_share * cell_scans.astype(float))[:, :, None]
    ok = voxel_scans >= need
    any_ok = ok.any(axis=2)
    first = ok.argmax(axis=2)
    voted = (z_min + first * z_bin).astype(np.float32)
    # The raw lowest return when it lies in (or above) the voted voxel: no outlier, the exact height
    # is kept as before (a voxel bottom alone sits up to z_bin below the surface and turned ordinary
    # returns one voxel up into obstacles: flat-field precision 0.998 -> 0.940, r9).
    return np.where(any_ok, np.maximum(voted, raw_lowest), raw_lowest)


def slope_limited_ground(height: np.ndarray, window: int, res: float, tan_max: float) -> np.ndarray:
    """Local ground under each cell: min over the square window of (height_j + tan_max * distance_ij).

    A surface no steeper than the arctan(tan_max) slope stays its own ground, so an obstacle band
    measured from it no longer turns a ramp or a hillside into obstacles (EXP_TERRAIN_003 r1: every
    ramp >= 15 deg was 'obstacle' against the plain window minimum). Anything rising faster than that
    (a box, a trunk, a wall) still stands above its neighbours' ground. Unobserved cells are +inf."""
    rows, cols = height.shape
    r = window // 2
    out = np.full(height.shape, np.inf, dtype=float)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            shifted = np.full(height.shape, np.inf, dtype=float)
            ys = slice(max(dy, 0), rows + min(dy, 0))
            yd = slice(max(-dy, 0), rows + min(-dy, 0))
            xs = slice(max(dx, 0), cols + min(dx, 0))
            xd = slice(max(-dx, 0), cols + min(-dx, 0))
            shifted[yd, xd] = height[ys, xs]
            out = np.minimum(out, shifted + tan_max * res * float(np.hypot(dx, dy)))
    return out


def slope_limited_envelope(height: np.ndarray, radius_cells: int, res: float, tan_max: float) -> np.ndarray:
    """Like slope_limited_ground over a (2 r + 1)^2 window, computed by r passes of a 3x3 propagation
    (a chamfer-style weighted distance transform; path length >= straight distance, so it never
    lowers the ground more than the exact window would). Cheap for wide windows (5 m, 11 m)."""
    out = np.array(height, dtype=float, copy=True)
    rows, cols = out.shape
    steps = [(dy, dx, tan_max * res * float(np.hypot(dx, dy))) for dy in (-1, 0, 1) for dx in (-1, 0, 1)
             if dx or dy]
    for _ in range(radius_cells):
        best = out.copy()
        for dy, dx, rise in steps:
            shifted = np.full(out.shape, np.inf)
            ys = slice(max(dy, 0), rows + min(dy, 0))
            yd = slice(max(-dy, 0), rows + min(-dy, 0))
            xs = slice(max(dx, 0), cols + min(dx, 0))
            xd = slice(max(-dx, 0), cols + min(-dx, 0))
            shifted[yd, xd] = out[ys, xs]
            best = np.minimum(best, shifted + rise)
        out = best
    return out


def plane_residual(height: np.ndarray, valid: np.ndarray, window: int, res: float,
                   min_share: float = 0.5, where: np.ndarray | None = None) -> np.ndarray:
    """Per cell, |height - the least-squares plane fitted to the valid cells of the window around it|
    (+inf where fewer than min_share of the window is valid or the fit is degenerate). Only cells in
    `where` (default: all valid cells) are solved; the others are +inf.

    A ramp or a hillside is planar at the scale of the rover's footprint, a rounded rock is not:
    cell-to-cell smoothness alone let 0.3 m rocks on the flat field pass as "climbable slope" and
    dropped them from /mapping/map (R16 WIP, test_sim_mapping recall 0.79)."""
    from scipy.ndimage import uniform_filter  # local import keeps the module importable without scipy

    v = valid.astype(float)
    z = np.where(valid, height, 0.0)
    rows, cols = height.shape
    yy, xx = np.indices((rows, cols), dtype=float)
    xx *= res
    yy *= res

    def mean(a):
        return uniform_filter(a, size=window, mode="constant", cval=0.0)

    out = np.full(height.shape, np.inf)
    n = mean(v)
    todo = valid & (n >= min_share) & (where if where is not None else True)
    if not todo.any():
        return out
    # Offsets from each cell would be better conditioned; with x, y in metres over <= 100 m float64 is ample.
    sx, sy, sz = mean(v * xx)[todo], mean(v * yy)[todo], mean(z)[todo]
    sxx, syy, sxy = mean(v * xx * xx)[todo], mean(v * yy * yy)[todo], mean(v * xx * yy)[todo]
    sxz, syz, nn = mean(z * xx)[todo], mean(z * yy)[todo], n[todo]
    a = np.stack([np.stack([sxx, sxy, sx], -1), np.stack([sxy, syy, sy], -1), np.stack([sx, sy, nn], -1)], -2)
    rhs = np.stack([sxz, syz, sz], -1)
    # Degenerate windows (cells on one line): the determinant vanishes against a well-spread window's.
    ok = np.abs(np.linalg.det(a)) > 1e-6 * nn ** 3 * (res * window) ** 4
    res_todo = np.full(nn.shape, np.inf)
    if ok.any():
        coef = np.linalg.solve(a[ok], rhs[ok][..., None])[..., 0]
        plane = coef[:, 0] * xx[todo][ok] + coef[:, 1] * yy[todo][ok] + coef[:, 2]
        res_todo[ok] = np.abs(height[todo][ok] - plane)
    out[todo] = res_todo
    return out


def drains_to_ground(height: np.ndarray, slope: np.ndarray, ground: np.ndarray, max_drop_m: float,
                     max_steps: int, any_downhill: bool = False, cone_deg: float = 180.0,
                     min_grade_deg: float = 0.0, cell_m: float = 0.2) -> np.ndarray:
    """Slope cells whose steepest way down reaches observed ground.

    From each slope cell, step to the 8-neighbour with the steepest drop (per metre, finite height, strictly
    lower). A cell drains to ground when that neighbour is a ground cell or a draining slope cell, within
    max_steps cells and with no single drop above max_drop_m. A slope cell with no lower neighbour (the
    bottom of a bowl) drains when none of its neighbours is unobserved.

    EXP_NAV_042: a ramp or a hillside runs down to ground. The end of the 1 m plateau trench, seen at a
    grazing angle, showed its far wall as a planar 'slope' (0.07 m deeper per cell) joined to the plateau
    top. It counted as climbable, and base_link came 0.73-0.76 m from the trench (owner rule 0.81 m).
    Its way down leads into the trench (obstacle cells), not to ground.

    any_downhill (EXP_NAV_048): a cell drains when ANY strictly lower 8-neighbour within max_drop_m drains, not only
    the steepest one. On the mountain flank the steepest neighbour of a smooth 16 deg cell was an observed cell whose
    band return was not yet confirmed (neither ground nor obstacle in /mapping/map, so never climbable); the cell
    became lethal while every neighbour around it was climbable, and the rover stalled (probe046 run 1). At the
    trench end every lower neighbour of the far wall still leads into the trench.
    cone_deg (EXP_NAV_049): ... only neighbours within this angle of the steepest direction (45 = the steepest and
    its two compass neighbours). Without it a pit rim drained sideways through a plateau neighbour lower by noise
    (0.01 m) and the rover came 0.92 m from the pit (EXP_NAV_048 approach run 2; 21 runs before >= 1.09 m). With 45
    a hillside cell still goes round an obstacle cluster below it on a diagonal (probe046 run 4, the summit).
    min_grade_deg (EXP_NAV_050): ... only for cells whose steepest drop is at least this grade; flatter cells keep the
    steepest rule. On flat ground the way down is noise (0.01 m per cell, ~3 deg): plateau cells beside a pit wall
    (in /mapping/map's obstacle band through the window minimum) drained through a noise neighbour, and the rover
    went along the pit rim to them and wedged (EXP_NAV_049 approach run 2). The mountain cells are 8-16 deg."""
    rows, cols = height.shape
    h = np.where(np.isfinite(height), height, np.inf)
    flat = np.arange(rows * cols).reshape(rows, cols)
    best_grade = np.zeros(h.shape)
    best_dir = np.zeros(h.shape)
    down = np.full(h.shape, -1)
    drop = np.zeros(h.shape)
    unseen_nb = np.zeros(h.shape, dtype=bool)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if not dx and not dy:
                continue
            nh = np.full(h.shape, np.inf)
            ni = np.full(h.shape, -1)
            ys, yd = slice(max(dy, 0), rows + min(dy, 0)), slice(max(-dy, 0), rows + min(-dy, 0))
            xs, xd = slice(max(dx, 0), cols + min(dx, 0)), slice(max(-dx, 0), cols + min(-dx, 0))
            nh[yd, xd] = h[ys, xs]
            ni[yd, xd] = flat[ys, xs]
            unseen_nb |= np.isinf(nh)
            with np.errstate(invalid="ignore"):
                diff = h - nh
            grade = diff / math.hypot(dx, dy)
            better = np.isfinite(grade) & (grade > best_grade)
            best_grade = np.where(better, grade, best_grade)
            best_dir = np.where(better, math.atan2(dy, dx), best_dir)
            down = np.where(better, ni, down)
            drop = np.where(better, diff, drop)
    has_down = down >= 0
    ok_step = has_down & (drop <= max_drop_m)
    target = np.where(has_down, down, 0).ravel()
    good = ground.copy()
    good |= slope & ~has_down & ~unseen_nb
    steps = []
    if any_downhill:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if not dx and not dy:
                    continue
                ys, yd = slice(max(dy, 0), rows + min(dy, 0)), slice(max(-dy, 0), rows + min(-dy, 0))
                xs, xd = slice(max(dx, 0), cols + min(dx, 0)), slice(max(-dx, 0), cols + min(-dx, 0))
                nh = np.full(h.shape, np.inf)
                nh[yd, xd] = h[ys, xs]
                with np.errstate(invalid="ignore"):
                    diff = h - nh
                allowed = np.isfinite(diff) & (diff > 0.0) & (diff <= max_drop_m)
                off = np.abs(np.arctan2(np.sin(math.atan2(dy, dx) - best_dir), np.cos(math.atan2(dy, dx) - best_dir)))
                allowed &= off <= math.radians(cone_deg) + 1e-6
                allowed &= best_grade >= math.tan(math.radians(min_grade_deg)) * cell_m - 1e-9  # m per cell
                steps.append((allowed, ys, yd, xs, xd))
    for _ in range(max(0, int(max_steps))):
        if any_downhill:
            reach = np.zeros(h.shape, dtype=bool)
            for allowed, ys, yd, xs, xd in steps:
                ng = np.zeros(h.shape, dtype=bool)
                ng[yd, xd] = good[ys, xs]
                reach |= allowed & ng
            steepest = ok_step & good.ravel()[target].reshape(rows, cols)
            new = good | (slope & (steepest | reach))
        else:
            new = good | (slope & ok_step & good.ravel()[target].reshape(rows, cols))
        if np.array_equal(new, good):
            break
        good = new
    return good & slope


def neighbour_max_abs_diff(height: np.ndarray, valid: np.ndarray) -> np.ndarray:
    """Per cell, the largest |height difference| to a valid 8-neighbour (0 where none)."""
    h = np.where(valid, height, np.nan)
    out = np.zeros(h.shape, dtype=float)
    rows, cols = h.shape
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            shifted = np.full(h.shape, np.nan)
            ys = slice(max(dy, 0), rows + min(dy, 0))
            yd = slice(max(-dy, 0), rows + min(-dy, 0))
            xs = slice(max(dx, 0), cols + min(dx, 0))
            xd = slice(max(-dx, 0), cols + min(-dx, 0))
            shifted[yd, xd] = h[ys, xs]
            with np.errstate(invalid="ignore"):
                diff = np.abs(h - shifted)
            out = np.fmax(out, np.nan_to_num(diff, nan=0.0))
    return out


def supported_steep(over: np.ndarray, min_cells: int, restore_edges: bool = False) -> np.ndarray:
    """Cells over the lethal slope whose 3x3 neighbourhood (themselves included) holds at least min_cells
    such cells. The slope estimate of a single cell overshoots at a crest or an edge: a 25 deg ramp read
    27-29 deg in a few isolated cells and stopped the rover on its way down (EXP_TERRAIN_007); a steeper
    surface is steep over an area. Steps and drops stay with step_hazard and the obstacle band.
    restore_edges (EXP_TERRAIN_010): over-threshold cells next to a kept cell are kept too. The majority alone
    also dropped the convex corners and rims of a real steep area; the planner cut the corner of the 30 deg
    ramp lane and the rover stuck there (EXP_TERRAIN_007 slopes runs 1 and 8). Isolated cells stay dropped."""
    over = over.astype(bool)
    rows, cols = over.shape

    def neighbourhood_count(mask):
        padded = np.zeros((rows + 2, cols + 2), dtype=np.int16)
        padded[1:-1, 1:-1] = mask
        return sum(padded[1 + dy:rows + 1 + dy, 1 + dx:cols + 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1))

    kept = over & (neighbourhood_count(over) >= min_cells)
    if restore_edges:
        kept = over & (neighbourhood_count(kept) >= 1)
    return kept


def fill_gaps(height: np.ndarray, valid: np.ndarray, min_neighbours: int = 5, max_spread_m: float = 0.25):
    """Single unobserved cells between LiDAR rings: an invalid cell with at least min_neighbours valid
    8-neighbours whose heights differ by at most max_spread_m takes their mean. One pass only, so a
    real hole (pit, cliff shadow) keeps its interior: its inner cells have few valid neighbours.
    Returns (filled mask, heights with the filled cells set)."""
    h = np.where(valid, height, 0.0)
    rows, cols = h.shape
    count = np.zeros(h.shape)
    total = np.zeros(h.shape)
    hi = np.full(h.shape, -np.inf)
    lo = np.full(h.shape, np.inf)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            ys = slice(max(dy, 0), rows + min(dy, 0))
            yd = slice(max(-dy, 0), rows + min(-dy, 0))
            xs = slice(max(dx, 0), cols + min(dx, 0))
            xd = slice(max(-dx, 0), cols + min(-dx, 0))
            v = np.zeros(h.shape, dtype=bool)
            v[yd, xd] = valid[ys, xs]
            hv = np.zeros(h.shape)
            hv[yd, xd] = h[ys, xs]
            count += v
            total += np.where(v, hv, 0.0)
            hi = np.where(v, np.maximum(hi, hv), hi)
            lo = np.where(v, np.minimum(lo, hv), lo)
    filled = ~valid & (count >= min_neighbours) & (hi - lo <= max_spread_m)
    out = np.where(filled, total / np.maximum(count, 1), height)
    return filled, out


def _shift(a: np.ndarray, k: int, axis: int, fill):
    """b[i] = a[i + k] along axis; fill where i + k is outside the grid."""
    out = np.full(a.shape, fill, dtype=a.dtype)
    n = a.shape[axis]
    if abs(k) >= n:
        return out
    src, dst = [slice(None)] * a.ndim, [slice(None)] * a.ndim
    if k >= 0:
        src[axis], dst[axis] = slice(k, None), slice(0, n - k)
    else:
        src[axis], dst[axis] = slice(0, n + k), slice(-k, None)
    out[tuple(dst)] = a[tuple(src)]
    return out


def bridge_narrow_gaps(height: np.ndarray, valid: np.ndarray, max_cells: int, max_step_m: float,
                       end_ok: np.ndarray | None = None, unseen_ok: np.ndarray | None = None,
                       end_max: float = np.inf, floor_max: float = np.inf, landing_cells: int = 0):
    """EXP_TERRAIN_009: a narrow gap the tracks span. Along a grid row or column, a run of at most max_cells
    gap cells between two end cells is bridged: its cells take the mean end height.
    - ends: valid, end_ok (e.g. seen from close by), not above end_max (a canopy), heights within max_step_m;
    - gap cells: valid and lower than both ends by more than max_step_m and below floor_max (deeper than the
      rover's own level: the ground between two boulders is not a gap), or not valid and unseen_ok (never
      returned although in the near view).
    A wider run (a pit, a wide trench), unequal ends (a cliff edge, a drop to lower ground) or any end that is
    itself in a hole keep the gap. landing_cells > 0 (2026-12-04, pit-edge finding): each end must continue
    outwards for that many further end cells within max_step_m of it, so a lone return inside a wide pit (the far
    wall's rim) is not a far edge. Returns (bridged mask, heights with the bridged cells set)."""
    bridged = np.zeros(height.shape, dtype=bool)
    out = np.array(height, dtype=float, copy=True)
    if max_cells <= 0:
        return bridged, out
    h = np.where(valid, height, np.nan)
    ends = valid & (np.ones(valid.shape, dtype=bool) if end_ok is None else end_ok)
    with np.errstate(invalid="ignore"):
        ends &= ~(h > end_max)
    unseen = ~valid & (np.ones(valid.shape, dtype=bool) if unseen_ok is None else unseen_ok)
    with np.errstate(invalid="ignore"):
        deep = valid & (h < floor_max)
    for axis in (0, 1):
        def landed(d):
            """Ends at offset d whose next landing_cells cells outwards (away from the gap) are ends at its level."""
            v, hv = _shift(ends, d, axis, False), _shift(h, d, axis, np.nan)
            step = 1 if d > 0 else -1
            for k in range(1, landing_cells + 1):
                vk, hk = _shift(ends, d + step * k, axis, False), _shift(h, d + step * k, axis, np.nan)
                with np.errstate(invalid="ignore"):
                    v = v & vk & (np.abs(hk - hv) <= max_step_m)
            return v, hv
        ends_b = {d: landed(-d) for d in range(1, max_cells + 1)}
        ends_f = {d: landed(d) for d in range(1, max_cells + 1)}
        gap_cells = {j: (_shift(unseen, j, axis, False), _shift(deep, j, axis, False), _shift(h, j, axis, np.nan))
                     for j in range(-max_cells + 1, max_cells)}
        level = np.full(height.shape, np.nan)
        for back in range(1, max_cells + 1):
            for fwd in range(1, max_cells + 2 - back):
                vb, hb = ends_b[back]
                vf, hf = ends_f[fwd]
                with np.errstate(invalid="ignore"):
                    ok = vb & vf & (np.abs(hb - hf) <= max_step_m)
                    floor = np.fmin(hb, hf) - max_step_m
                    # every cell of the run (offsets -back+1 .. fwd-1, this one included) is in the gap
                    for j in range(-back + 1, fwd):
                        uj, dj, hj = gap_cells[j]
                        ok &= uj | (dj & (hj < floor))
                new = ok & np.isnan(level)
                level[new] = ((hb + hf) / 2.0)[new]
        hit = np.isfinite(level)
        out[hit & ~bridged] = level[hit & ~bridged]
        bridged |= hit
    return bridged, out


def step_hazard(ground: np.ndarray, ground_seen: np.ndarray, max_step_m: float) -> np.ndarray:
    """Cells on either side of a ground step higher than max_step_m."""
    return ground_seen & (neighbour_max_abs_diff(ground, ground_seen) > max_step_m)


def negative_margin(step: np.ndarray, shadow: np.ndarray, ground: np.ndarray, ground_seen: np.ndarray,
                    rover_ground_z: float, max_step_m: float, res: float, margin_m: float) -> np.ndarray:
    """Cells within margin_m of a negative hazard: a step cell whose ground lies more than max_step_m below the
    rover's ground (the floor side of a pit, trench or cliff edge) or a near-view shadow (a drop the LiDAR could
    not see into). A wall or box has its low side at the rover's level, so rock and box gaps get no margin.
    EXP_NAV_022 (2026-12-08): the closest pit passes were side-on; the lethal edge ran >= 0.5 m outside the rim
    and the 0.386 m half width put base_link ~0.9 m from it (owner rule 0.92 m). margin_m <= 0: none."""
    if margin_m <= 0.0:
        return np.zeros_like(step, dtype=bool)
    from scipy.ndimage import binary_dilation, distance_transform_edt  # local: module importable without scipy
    below = ground_seen & np.isfinite(ground) & (np.nan_to_num(ground, nan=np.inf) < rover_ground_z - max_step_m)
    floor_side = step & below
    # step_hazard marks both sides of a step: take the rim cells beside the floor side too, so the margin
    # grows outwards from the rim the rover approaches, not only from the pit floor.
    seed = (step & binary_dilation(floor_side, structure=np.ones((3, 3), dtype=bool))) | shadow
    if not seed.any():
        return np.zeros_like(step, dtype=bool)
    return (distance_transform_edt(~seed) * res <= margin_m + 1e-6) & ~seed


def cell_centres(shape, origin: float, res: float):
    rows, cols = shape
    xs = origin + (np.arange(cols) + 0.5) * res
    ys = origin + (np.arange(rows) + 0.5) * res
    return np.meshgrid(xs, ys)


def view_sector(cx: np.ndarray, cy: np.ndarray, x: float, y: float, yaw: float,
                r_min: float, r_max: float, half_fov: float, min_forward: float | None = None,
                only_near: tuple[float, float, float] | None = None) -> np.ndarray:
    """Cells between r_min and r_max ahead of (x, y, yaw) within +-half_fov (radians).

    min_forward (EXP_NAV_037): only cells whose centre lies at least this far ahead of (x, y) along yaw, i.e. in
    front of the sensor's mount plane. The forward-pitched LiDAR returns no ground behind that plane; the sector's
    sides beside the hull (r 1.0-1.4 m, 45-60 deg) lie there, and a never-seen cell beside the start pose became a
    shadow when the rover turned in place (start lock, probe039 run 2).
    only_near (EXP_NAV_039) = (x0, y0, radius): min_forward applies only to cells within radius of (x0, y0) (the
    start pose: ground there was never seen, the rover was placed on it); elsewhere the whole sector as before.
    Everywhere (EXP_NAV_037) it changed the mountain routes (side shadows had kept the rover off the flanks)."""
    dx, dy = cx - x, cy - y
    r = np.hypot(dx, dy)
    bearing = np.arctan2(dy, dx) - yaw
    bearing = np.arctan2(np.sin(bearing), np.cos(bearing))
    view = (r >= r_min) & (r <= r_max) & (np.abs(bearing) <= half_fov)
    if min_forward is not None:
        behind = dx * math.cos(yaw) + dy * math.sin(yaw) < min_forward
        if only_near is not None:
            behind &= np.hypot(cx - only_near[0], cy - only_near[1]) <= only_near[2]
        view &= ~behind
    return view


def shadow_hazard(observed: np.ndarray, in_view_scans: np.ndarray, driven: np.ndarray, min_views: int,
                  low_edge: np.ndarray | None = None, edge_cells: int = 2) -> np.ndarray:
    """Never-returned cells that were inside the near view for at least min_views scans and, when
    low_edge is given, lie within edge_cells of an observed ground cell at or below the rover's level.
    Ground hidden ABOVE the sensor (a platform top seen from its ramp foot) is occluded, not a drop:
    without that condition it became a lethal shadow and blocked every elevated goal (EXP_TERRAIN_003)."""
    hazard = ~observed & ~driven & (in_view_scans >= min_views)
    if low_edge is not None:
        near = low_edge.copy()
        rows, cols = near.shape
        for dy in range(-edge_cells, edge_cells + 1):
            for dx in range(-edge_cells, edge_cells + 1):
                ys = slice(max(dy, 0), rows + min(dy, 0))
                yd = slice(max(-dy, 0), rows + min(-dy, 0))
                xs = slice(max(dx, 0), cols + min(dx, 0))
                xd = slice(max(-dx, 0), cols + min(-dx, 0))
                near[yd, xd] |= low_edge[ys, xs]
        hazard &= near
    return hazard


def keep_shadows(shadow: np.ndarray, memory: np.ndarray, observed: np.ndarray, driven: np.ndarray):
    """EXP_NAV_005: a shadow (never-returned ground judged a drop from a vantage at or above its edge) stays a
    shadow until the cell returns or is driven. shadow_hazard depends on the rover's level (low_edge): from a
    ramp foot the platform's far edge is above the rover and its unseen cells are "occluded", from the platform
    they are a drop. The planner then sent the rover up, back down and up again (EXP_NAV_004, 25 deg).
    Returns (shadow now, updated memory)."""
    memory = (memory | shadow) & ~observed & ~driven
    return memory.copy(), memory


def footprint_cells(cx: np.ndarray, cy: np.ndarray, x: float, y: float, yaw: float,
                    box_min_xy, box_max_xy) -> np.ndarray:
    """Cells whose centre lies inside the body box (base_link x/y bounds) at pose."""
    c, s = math.cos(yaw), math.sin(yaw)
    dx, dy = cx - x, cy - y
    u, v = c * dx + s * dy, -s * dx + c * dy
    return (u >= box_min_xy[0]) & (u <= box_max_xy[0]) & (v >= box_min_xy[1]) & (v <= box_max_xy[1])


def release_own_footprint(traversability: np.ndarray, cx: np.ndarray, cy: np.ndarray, pose, box_min_xy,
                          box_max_xy, margin_m: float) -> np.ndarray:
    """Lethal (100) cells under the body box grown by margin_m at pose (x, y, yaw) set to 99, in place.

    The body stands there, so nothing rigid of obstacle height does; a cell voted lethal only once it was
    under the hull (a grass tuft, EXP_ROBUST_004) must not leave Nav2's footprint "in collision" with
    nowhere to go. Cost stays the highest passable one: navigation only, no safety statement."""
    lo = np.asarray(box_min_xy, dtype=float) - margin_m
    hi = np.asarray(box_max_xy, dtype=float) + margin_m
    here = footprint_cells(cx, cy, pose[0], pose[1], pose[2], lo, hi) & (traversability >= 100)
    traversability[here] = 99
    return here


def _grid_lines(rows: int, cols: int):
    """(row index array, col index array, cell step in cells) for every row, column and both diagonals."""
    r_all, c_all = np.arange(rows), np.arange(cols)
    for r in range(rows):
        yield np.full(cols, r), c_all, 1.0
    for c in range(cols):
        yield r_all, np.full(rows, c), 1.0
    for k in range(-(rows - 1), cols):
        r = np.arange(max(0, -k), min(rows, cols - k))
        yield r, r + k, math.sqrt(2.0)
        yield r, cols - 1 - (r + k), math.sqrt(2.0)


def narrow_passages(lethal: np.ndarray, res: float, max_width_m: float, min_cells: int = 1,
                    bound: np.ndarray | None = None) -> np.ndarray:
    """Cells of a straight run of non-lethal cells bounded by lethal cells at both ends and at most
    max_width_m long (cell count x step), along rows, columns or either diagonal (step res * sqrt(2)).
    Only lethal clusters (8-connected) of at least min_cells cells bound a run: scattered single lethal
    cells on rough ground would otherwise wall off ground the rover drives through (EXP_NAV_053 offline
    check, slopes platform).

    The planner treats the rover as its inscribed circle and plans through an opening the padded body
    cannot pass; the controller then refuses it at the mouth ("collision ahead") on every retry
    (EXP_NAV_052: 1.30 m tree/boulder gap, 1.0 m in the 0.2 m map, padded body 0.972 m). Unknown cells
    count as non-lethal; a run that reaches the grid edge is never closed.

    bound (EXP_NAV_071): only these cells of the clusters end a run (cluster sizes still count every lethal cell).
    A ramp's side edges read as obstacle band where the ground beside the ramp pulls the local ground down; they
    are no standing obstacle and the 2026-12-10 decision does not let them bound an opening. EXP_NAV_069 (all weak
    cells) reopened pillar gaps in the survey; EXP_NAV_070 (only runs between two weak ends) kept closing the plateau
    top. The caller passes weak cells near a drop only."""
    out = np.zeros(lethal.shape, dtype=bool)
    if max_width_m <= 0.0:
        return out
    if min_cells > 1:
        from scipy.ndimage import label
        labels, _ = label(lethal, structure=np.ones((3, 3), bool))
        sizes = np.bincount(labels.ravel())
        sizes[0] = 0
        lethal = sizes[labels] >= min_cells
    if bound is not None:
        lethal = lethal & bound
    rows, cols = lethal.shape
    for rr, cc, step in _grid_lines(rows, cols):
        idx = np.flatnonzero(lethal[rr, cc])
        if idx.size < 2:
            continue
        free = np.diff(idx) - 1
        for k in np.flatnonzero((free >= 1) & (free * step * res <= max_width_m + 1e-6)):
            a, b = idx[k] + 1, idx[k + 1]
            out[rr[a:b], cc[a:b]] = True
    return out


def _segment_cells(r0: int, c0: int, r1: int, c1: int):
    """Cells of the straight segment between two cells, 4-connected (no diagonal step an 8-connected
    path could slip through)."""
    cells = [(r0, c0)]
    n = 2 * max(abs(r1 - r0), abs(c1 - c0))
    r, c = r0, c0
    for k in range(1, n + 1):
        tr = int(round(r0 + (r1 - r0) * k / n))
        tc = int(round(c0 + (c1 - c0) * k / n))
        if tr != r and tc != c:
            cells.append((tr, c))
        r, c = tr, tc
        cells.append((r, c))
    return cells


def level_with_free_ground(lowest: np.ndarray, free: np.ndarray, tol_m: float) -> np.ndarray:
    """Cells with an 8-neighbour in `free` whose lowest return is within tol_m of their own (EXP_NAV_071).

    An obstacle-band cell level with drivable ground beside it is no standing obstacle seen from there: a ramp's
    side band continues the ramp surface the rover drives on. A stone, box or trunk stands above the free ground
    around it. Unobserved (nan/inf) cells are never level."""
    z = np.where(np.isfinite(lowest), lowest, np.nan)
    rows, cols = z.shape
    out = np.zeros(z.shape, dtype=bool)
    with np.errstate(invalid="ignore"):
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy == 0 and dx == 0:
                    continue
                ys = slice(max(dy, 0), rows + min(dy, 0))
                yd = slice(max(-dy, 0), rows + min(-dy, 0))
                xs = slice(max(dx, 0), cols + min(dx, 0))
                xd = slice(max(-dx, 0), cols + min(-dx, 0))
                out[yd, xd] |= free[ys, xs] & (np.abs(z[yd, xd] - z[ys, xs]) <= tol_m)
    return out


def near_drop(lowest: np.ndarray, radius_cells: int, drop_m: float) -> np.ndarray:
    """Observed cells with a cell more than drop_m lower within radius_cells (square window) (EXP_NAV_071).

    A ramp's or plateau's side band sits between its own surface and the drop beside it; a false obstacle cell on
    flat ground beside a pillar has no drop near it. Unobserved (nan/inf) cells are never near a drop."""
    ok = np.isfinite(lowest)
    z = np.where(ok, lowest, np.inf)
    low = minimum_filter(z, size=2 * max(0, int(radius_cells)) + 1, mode="nearest")
    with np.errstate(invalid="ignore"):
        return ok & (z - low > drop_m)


def edge_band_cells(lowest: np.ndarray, candidate: np.ndarray, free: np.ndarray, tan_slope: np.ndarray, res: float,
                    drop_m: float, radius_cells: int, passes: int, level_m: float,
                    max_step_m: float = math.inf) -> np.ndarray:
    """Obstacle-band cells that are the ramp surface beside a vertical edge (EXP_NAV_073).

    The local ground of a cell beside a ramp's or plateau's side drop is pulled down by the lower ground (the slope-
    limited ground and the NAT_008 plane), so the ramp surface up to ~1 m in from the edge reads as obstacle band
    and the 3 m plateau access ramp kept 1.2 m (EXP_RELEASE_010 battery c1: the padded body touched the band and the
    rover stalled on the ramp). A candidate cell (obstacle band, not standing) clears when
    - it lies within radius_cells of a rim (a cell more than drop_m above a neighbour: a vertical edge, not a slope),
      but is no rim itself (the rim stays lethal), and
    - its lowest return continues free sloped ground beside it: within level_m plus that neighbour's slope over the
      cell step. Cleared cells count as free for the next pass (passes in all), so the band clears from the free
      side out to the rim.
    A stone stands at least obstacle_min above the ground around it and fails the level test (offline over nat021:
    stone capture unchanged).
    - EXP_NAV_076: and no observed neighbour differs from it by more than max_step_m. The ramp surface is smooth cell
      to cell; the face of a rock or a box drops 0.3-0.5 m within one cell without being a rim and cleared there
      (EXP_RELEASE_011 test_sim_mapping: 9-26 /mapping/map obstacle cells not lethal; nav075 rocky 24-28 cells)."""
    ok = np.isfinite(lowest)
    z = np.where(ok, lowest, np.inf)
    with np.errstate(invalid="ignore"):
        rim = ok & (z - minimum_filter(z, size=3, mode="nearest") > drop_m)
    r = max(0, int(radius_cells))
    near = binary_dilation(rim, structure=np.ones((2 * r + 1, 2 * r + 1), dtype=bool)) if r > 0 else rim
    cand = candidate & ok & near & ~rim
    if math.isfinite(max_step_m):
        cand &= neighbour_max_abs_diff(lowest, ok) <= max_step_m
    zq = np.where(ok, lowest, np.nan)
    tan = np.nan_to_num(tan_slope, nan=0.0)
    rows, cols = z.shape
    cleared = np.zeros(z.shape, dtype=bool)
    for _ in range(max(1, int(passes))):
        src = free | cleared
        level = np.zeros(z.shape, dtype=bool)
        with np.errstate(invalid="ignore"):
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if dy == 0 and dx == 0:
                        continue
                    ys = slice(max(dy, 0), rows + min(dy, 0))
                    yd = slice(max(-dy, 0), rows + min(-dy, 0))
                    xs = slice(max(dx, 0), cols + min(dx, 0))
                    xd = slice(max(-dx, 0), cols + min(-dx, 0))
                    tol = level_m + res * math.hypot(dx, dy) * tan[ys, xs]
                    level[yd, xd] |= src[ys, xs] & (np.abs(zq[yd, xd] - zq[ys, xs]) <= tol)
        new = cand & ~cleared & level
        if not new.any():
            break
        cleared |= new
    return cleared


def narrow_pair_segments(lethal: np.ndarray, res: float, max_width_m: float, min_cells: int = 1,
                         bound: np.ndarray | None = None) -> np.ndarray:
    """Cells of the straight segment between the closest cells of two lethal clusters (8-connected, at least
    min_cells cells each) whose free opening is at most max_width_m (closest cell centres at most
    max_width_m + res apart, at least one free cell between them).

    Complements narrow_passages(): two clusters offset so that no row, column or diagonal runs from one to
    the other leave an opening the line scan never sees (EXP_NAV_053 mountain run 10: tree/boulder gap
    mouth, cells about 1.4 m apart diagonally offset). One 4-connected wall between the closest cells is
    enough to keep the planner out of the opening. bound: as in narrow_passages(), only these cells of a cluster
    end a segment (EXP_NAV_071)."""
    out = np.zeros(lethal.shape, dtype=bool)
    if max_width_m <= 0.0:
        return out
    from scipy.ndimage import find_objects, label
    labels, n = label(lethal, structure=np.ones((3, 3), bool))
    if n < 2:
        return out
    sizes = np.bincount(labels.ravel())
    boxes = find_objects(labels)
    keep = [k for k in range(1, n + 1) if sizes[k] >= max(min_cells, 1)]
    lim = (max_width_m + res) / res + 1e-6
    cells = {}
    for k in keep:
        sl = boxes[k - 1]
        mine = labels[sl] == k
        if bound is not None:
            mine = mine & bound[sl]
        rc = np.argwhere(mine)
        cells[k] = rc + np.array([sl[0].start, sl[1].start])
    keep = [k for k in keep if len(cells[k])]
    for i, a in enumerate(keep):
        sa = boxes[a - 1]
        for b in keep[i + 1:]:
            sb = boxes[b - 1]
            gy = max(sa[0].start - sb[0].stop + 1, sb[0].start - sa[0].stop + 1, 0)
            gx = max(sa[1].start - sb[1].stop + 1, sb[1].start - sa[1].stop + 1, 0)
            if math.hypot(gx, gy) > lim:
                continue
            A, B = cells[a], cells[b]
            d = np.hypot(A[:, None, 0] - B[None, :, 0], A[:, None, 1] - B[None, :, 1])
            ia, ib = np.unravel_index(int(np.argmin(d)), d.shape)
            if d[ia, ib] > lim or d[ia, ib] < 2.0:
                continue
            for r, c in _segment_cells(int(A[ia, 0]), int(A[ia, 1]), int(B[ib, 0]), int(B[ib, 1])):
                out[r, c] = True
    return out & ~lethal


def contact_offset(ground_mean: np.ndarray, ground_ok: np.ndarray, origin: float, res: float,
                   map_from_base: np.ndarray, box_min_xy, box_max_xy, below_base_m: float,
                   percentile: float = 75.0, min_samples: int = 12, spacing: float = 0.1):
    """Height correction from the ground the rover stands on: mapped ground under the body minus the
    track contact plane (base_link - below_base_m, rotated with the body's roll and pitch), as the
    given percentile over the footprint samples; None with fewer than min_samples mapped samples.

    The body rests on the highest support (a crest under the middle, ground falling away front and
    back), so a high percentile, not the median. The cells under the body were mapped earlier from
    in front; matching them keeps the 2.5D map consistent while the pose height drifts (track slip
    on a 15 deg ramp: +0.22 m, GLIM: -0.13 m, EXP_TERRAIN_003 r8-r11)."""
    us = np.arange(box_min_xy[0] + spacing / 2, box_max_xy[0], spacing)
    vs = np.arange(box_min_xy[1] + spacing / 2, box_max_xy[1], spacing)
    u, v = np.meshgrid(us, vs)
    pts = np.stack([u.ravel(), v.ravel(), np.full(u.size, -below_base_m)], axis=1)
    m = pts @ map_from_base[:3, :3].T + map_from_base[:3, 3]
    ix = np.floor((m[:, 0] - origin) / res).astype(int)
    iy = np.floor((m[:, 1] - origin) / res).astype(int)
    rows, cols = ground_mean.shape
    inside = (ix >= 0) & (iy >= 0) & (ix < cols) & (iy < rows)
    ix, iy, mz = ix[inside], iy[inside], m[inside, 2]
    ok = ground_ok[iy, ix]
    if ok.sum() < min_samples:
        return None
    return float(np.percentile(ground_mean[iy[ok], ix[ok]] - mz[ok], percentile))


def scan_ground(xyz_map: np.ndarray, origin: float, res: float, cells: int, band_m: float):
    """One scan's ground per cell: (flat cell indices, mean height of the returns within band_m above the
    scan's own lowest return in that cell). Points outside the grid are dropped."""
    ix = np.floor((xyz_map[:, 0] - origin) / res).astype(np.int64)
    iy = np.floor((xyz_map[:, 1] - origin) / res).astype(np.int64)
    ok = (ix >= 0) & (ix < cells) & (iy >= 0) & (iy < cells)
    flat, z = iy[ok] * cells + ix[ok], xyz_map[ok, 2]
    if len(flat) == 0:
        return np.zeros(0, dtype=np.int64), np.zeros(0)
    ids, inv = np.unique(flat, return_inverse=True)
    lowest = np.full(len(ids), np.inf)
    np.minimum.at(lowest, inv, z)
    band = z <= lowest[inv] + band_m
    total, count = np.zeros(len(ids)), np.zeros(len(ids))
    np.add.at(total, inv[band], z[band])
    np.add.at(count, inv[band], 1)
    return ids, total / np.maximum(count, 1)


def anchor_residual(ids: np.ndarray, ground: np.ndarray, anchor_sum: np.ndarray, anchor_n: np.ndarray,
                    anchor_scans: int, min_cells: int):
    """Median of (scan ground - frozen anchor) over the cells anchored in at least anchor_scans earlier
    scans, and how many cells it used; (None, n) below min_cells. Also returns the mask of the scan's
    cells that are not frozen yet (their ground still feeds the anchor).

    R18: the 2.5D map needs one consistent height. The ground-contact correction (contact_offset) chained
    on the map it corrected: on rough ground the tracks rest on crests above the mean ground, the offset
    walked down ~4 mm per metre (-0.12 m over a 28 m lane even with the true pose), and on the way back
    the same ground came in 0.1-0.2 m lower than mapped. The lower returns became the cell's ground and
    the real surface an obstacle (EXP_ROBUST_003). A cell's anchor is frozen after its first
    anchor_scans scans, so a later scan is compared with how the ground was first mapped, not with
    itself."""
    flat_sum, flat_n = anchor_sum.reshape(-1), anchor_n.reshape(-1)
    frozen = flat_n[ids] >= anchor_scans
    used = int(frozen.sum())
    if used < min_cells:
        return None, used, ~frozen
    residual = ground[frozen] - flat_sum[ids[frozen]] / flat_n[ids[frozen]]
    return float(np.median(residual)), used, ~frozen


def thin_ground(xyz: np.ndarray, cell_m: float, band_m: float, keep_every: int,
                keep_cell_m: float | None = None) -> np.ndarray:
    """Keep mask for a LiDAR scan in base_link: points within band_m above the local ground keep only
    every keep_every-th one (keep_every <= 0: one per cell); everything above the band is kept.

    The local ground is the lowest point of each cell_m x cell_m column, so it follows a slope or a
    dome (a 3x3-cell minimum did not: over 1.5 m an 18 deg slope already rises more than the band).
    GLIM's body-plane crop dropped everything below the body plane: on a convex mountain top that is
    the whole visible ground, and GLIM drifted ~1 m (EXP_TERRAIN_004)."""
    keep = np.ones(len(xyz), dtype=bool)
    if len(xyz) == 0:
        return keep
    ij = np.floor(xyz[:, :2] / cell_m).astype(np.int64)
    ij -= ij.min(axis=0)
    shape = tuple(ij.max(axis=0) + 1)
    local = np.full(shape, np.inf)
    np.minimum.at(local, (ij[:, 0], ij[:, 1]), xyz[:, 2])
    ground = xyz[:, 2] < local[ij[:, 0], ij[:, 1]] + band_m
    idx = np.flatnonzero(ground)
    if keep_every <= 0:
        # Area-uniform: one ground point per cell (its lowest). The LiDAR samples near ground far denser
        # than far ground, so a stride (keep_every > 0) still let the near ground dominate on flat
        # ground and GLIM jumped 4-10 m at the mountain foot (EXP_TERRAIN_004 hm35/hm36).
        keep[idx] = False
        kc = keep_cell_m or cell_m
        kij = np.floor(xyz[idx, :2] / kc).astype(np.int64)
        kij -= kij.min(axis=0)
        flat = kij[:, 0] * (int(kij[:, 1].max()) + 1) + kij[:, 1]
        order = np.lexsort((xyz[idx, 2], flat))
        first = np.ones(len(order), dtype=bool)
        first[1:] = flat[order][1:] != flat[order][:-1]
        keep[idx[order[first]]] = True
        return keep
    keep[idx] = (np.arange(len(idx)) % int(keep_every)) == 0
    return keep


def falling_ground(xyz: np.ndarray, cell_m: float, band_m: float, keep_cell_m: float,
                   plane_z: float, fall_m: float) -> np.ndarray:
    """Keep mask for a LiDAR scan in base_link: GLIM's body-plane crop (drop everything below
    plane_z + band_m), except where the terrain falls away below the body plane (the lowest point of
    the cell_m column below plane_z - fall_m). There the ground is thinned to one point per
    keep_cell_m (thin_ground) and everything else is kept.

    Thinning everywhere (thin_ground) kept GLIM on the convex mountain top, but the flat ground it also
    kept misplaced GLIM's relocalisation after a LiDAR outage by 2.05 m and let GLIM's odometry run
    away at the mountain foot (EXP_TERRAIN_004 g5-g12); on flat or rising ground this is the crop."""
    keep = np.ones(len(xyz), dtype=bool)
    if len(xyz) == 0:
        return keep
    cropped = xyz[:, 2] < plane_z + band_m
    ij = np.floor(xyz[:, :2] / cell_m).astype(np.int64)
    ij -= ij.min(axis=0)
    local = np.full(tuple(ij.max(axis=0) + 1), np.inf)
    np.minimum.at(local, (ij[:, 0], ij[:, 1]), xyz[:, 2])
    falls = local[ij[:, 0], ij[:, 1]] < plane_z - fall_m
    thinned = thin_ground(xyz, cell_m, band_m, 0, keep_cell_m)
    keep[cropped] = (thinned & falls)[cropped]
    return keep


def planar_observability(xyz: np.ndarray, voxel_m: float = 0.5, min_points: int = 6,
                         max_thickness: float = 0.3, lever_m: float = 5.0, max_range_m: float = 40.0,
                         min_spread: float = 0.3) -> np.ndarray:
    """How well a scan (in base_link) pins the rover's x, y and yaw: eigenvalues (ascending) of the
    3x3 information matrix sum(J J^T), J = [n_x, n_y, (p x n)_z / lever_m], over the surface normals
    n of the planar voxels (point-to-plane registration, Zhang & Singh 2016 degeneracy; X-ICP).

    Flat ground has vertical normals and adds nothing; a single wall pins one direction only; trees,
    rocks, walls around and slopes pin all three. The smallest eigenvalue is roughly the number of
    voxels pinning the weakest direction (EXP_TERRAIN_004: GLIM ran away 1.5-14 m on a bare plain
    where it was near zero). Voxels thicker than max_thickness x their extent (not a surface) are skipped,
    and so are voxels narrower than min_spread x their extent (a line, not a surface): a voxel of bare
    ground far out holds one LiDAR ring, an arc whose "normal" is any direction across it, and the ring
    noise tilted 248 of them sideways on the Z6 plain (smallest eigenvalue 19 instead of ~0, EXP_ROBUST_002)."""
    if len(xyz) == 0:
        return np.zeros(3)
    xyz = xyz[np.hypot(xyz[:, 0], xyz[:, 1]) < max_range_m]
    if len(xyz) < min_points:
        return np.zeros(3)
    key = np.floor(xyz / voxel_m).astype(np.int64)
    _, inv, counts = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    inv = inv.reshape(-1)
    n_vox = len(counts)
    s1 = np.zeros((n_vox, 3))
    np.add.at(s1, inv, xyz)
    s2 = np.zeros((n_vox, 3, 3))
    np.add.at(s2, inv, xyz[:, :, None] * xyz[:, None, :])
    ok = counts >= min_points
    if not ok.any():
        return np.zeros(3)
    c = counts[ok][:, None]
    mean = s1[ok] / c
    cov = s2[ok] / c[:, :, None] - mean[:, :, None] * mean[:, None, :]
    w, v = np.linalg.eigh(cov)                      # ascending; v[:, :, 0] is the normal
    extent = np.maximum(w[:, 2], 1e-12)
    planar = (w[:, 0] <= (max_thickness ** 2) * extent) & (w[:, 1] >= (min_spread ** 2) * extent)
    n = v[planar][:, :, 0]
    p = mean[planar]
    jac = np.stack([n[:, 0], n[:, 1], (p[:, 0] * n[:, 1] - p[:, 1] * n[:, 0]) / lever_m], axis=1)
    return np.linalg.eigvalsh(jac.T @ jac)


def yaw_of(rotation: np.ndarray) -> float:
    return math.atan2(rotation[1, 0], rotation[0, 0])


class RayVoxelCounter:
    """Fine voxel ray statistics for permeable cover (V1, docs/15_research/VEGETATION_TRAVERSABILITY.md).

    Per voxel of a fixed world box: in how many scans a ray ended in it (hit) and in how many a ray passed
    through it to end farther away (pass), each counted once per scan. Grass lets most rays through, a
    rock or trunk stops them. EXP_VEG_001 (sim, 5 cm voxels): ot median hit ratio 0.13, a 3-6 cm stake 0.35."""

    def __init__(self, origin_xyz, size_xyz, voxel_m: float = 0.05, step_m: float = 0.025, max_range_m: float = 10.0):
        self.origin = np.asarray(origin_xyz, dtype=float)
        self.vox = float(voxel_m)
        self.shape = tuple(int(round(s / self.vox)) for s in size_xyz)
        self.step, self.max_range = float(step_m), float(max_range_m)
        self.hits = np.zeros(self.shape, np.int32)
        self.passes = np.zeros(self.shape, np.int32)
        self.pass_cols = np.zeros(self.shape[:2], np.int32)  # per (x, y) column: scans that passed through it

    def _lin(self, p):
        ijk = np.floor((p - self.origin) / self.vox).astype(np.int64)
        ok = np.all((ijk >= 0) & (ijk < np.asarray(self.shape)), axis=1)
        return np.ravel_multi_index(tuple(ijk[ok].T), self.shape)

    def add_scan(self, sensor_xyz, points_xyz, chunk: int = 2000):
        """One scan: sensor origin and its returns, both in the box's frame (map)."""
        origin = np.asarray(sensor_xyz, dtype=float)
        pts = np.asarray(points_xyz, dtype=float)
        d = np.linalg.norm(pts - origin, axis=1)
        keep = (d > 0.3) & (d < self.max_range)
        pts, d = pts[keep], d[keep]
        if not len(pts):
            return
        # Passes once per scan per voxel: mark, count the marks, clear (no sort of millions of samples).
        if not hasattr(self, "_mark"):
            self._mark = np.zeros(self.hits.size, dtype=bool)
        mark, flat_hits, flat_passes = self._mark, self.hits.reshape(-1), self.passes.reshape(-1)
        flat_hits[np.unique(self._lin(pts))] += 1
        u = (pts - origin) / d[:, None]
        steps = np.arange(1, int(self.max_range / self.step) + 1) * self.step
        for k in range(0, len(pts), chunk):
            uu, dd = u[k:k + chunk], d[k:k + chunk]
            samples = origin + uu[:, None, :] * steps[None, :, None]
            samples = samples[steps[None, :] < dd[:, None] - 1.5 * self.vox]
            mark[self._lin(samples)] = True
        passed = np.flatnonzero(mark)
        flat_passes[passed] += 1
        mark[passed] = False
        cols = np.zeros(self.pass_cols.size, dtype=bool)
        cols[passed // self.shape[2]] = True
        self.pass_cols.reshape(-1)[cols] += 1


def cover_classify(hits: np.ndarray, passes: np.ndarray, pass_cols: np.ndarray, band: np.ndarray, top_m: np.ndarray,
                   cell_vox: int, eval_band: np.ndarray | None = None, under_top: np.ndarray | None = None,
                   min_hits: int = 2, min_ratio: float = 0.8, min_extent_vox: int = 6, halo_cells: int = 2,
                   max_hit_share: float = 0.3, min_passes: int = 20, min_pass_scans: int = 3, min_top_m: float = 0.25,
                   low_top_max_share: float = 0.05):
    """Rigid, permeable-cover and decided cells from fine voxel ray counts (V1, EXP_VEG_001).

    hits, passes, band: (x, y, z) voxels; band marks the voxels inside the obstacle height band above the
    local ground; eval_band (default band) the part whose hits and passes measure permeability (up to the
    hull height: rays passing over a 1 m box are no evidence that the hull can pass). pass_cols: (x, y)
    scans whose rays passed through each voxel column (any height). top_m: (x, y) height above the ground
    of the top of each column's highest band voxel with a hit (nan: none). Returns three
    (x/cell_vox, y/cell_vox) bool grids:

    - rigid: within halo_cells of a cell holding a connected (26-neighbour) set of solid band voxels that
      spans at least min_extent_vox voxels horizontally. A voxel is solid when rays ended in it in at least
      min_hits scans and in at least min_ratio of the scans that reached it. A rock or bush face forms one
      large set; grass blades form small scattered ones. The halo keeps the curved edges of a rigid object,
      whose own voxels are partly passed, from reading as cover.
    - cover: not rigid, enough evidence (rays passed through the cell's band in at least min_passes voxel
      counts, and through its column in at least min_pass_scans scans), at most max_hit_share of its band
      counts are hits (positive evidence of permeability), and the returns
      reach at least min_top_m, or at most low_top_max_share of the counts in the band voxels up to each
      column's top (under_top) are hits, over at least min_passes passes: lower returns that do stop the
      rays cannot be told from a low rock and stay with the plain rule.
    - decided: rigid, or enough evidence as above (either way).

    Offline (EXP_VEG_001): tall grass lane crossable for a 0.45 m radius; no mapping-world object loses all
    its lethal cells. Thin rigid stakes (3-6 cm) are not found (need camera V4 or contact V5)."""
    from scipy.ndimage import binary_dilation, find_objects, label
    total = hits + passes
    solid = band & (hits >= min_hits) & (hits >= min_ratio * np.maximum(total, 1))
    labels, n = label(solid, structure=np.ones((3, 3, 3), bool))
    big = np.zeros(n + 1, dtype=bool)
    for k, sl in enumerate(find_objects(labels), start=1):
        big[k] = max(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start) >= min_extent_vox
    nx, ny = hits.shape[0] // cell_vox, hits.shape[1] // cell_vox

    def per_cell(a, how):
        a = a[: nx * cell_vox, : ny * cell_vox].reshape(nx, cell_vox, ny, cell_vox)
        if how == "any":
            return a.any(axis=(1, 3))
        if how == "sum":
            return a.sum(axis=(1, 3))
        if how == "maxint":
            return a.max(axis=(1, 3))
        return np.where(np.isfinite(a), a, -np.inf).max(axis=(1, 3))

    rigid = per_cell((big[labels] & solid).any(axis=2), "any")
    if halo_cells > 0 and rigid.any():
        r = int(halo_cells)
        yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
        rigid = binary_dilation(rigid, structure=(xx * xx + yy * yy) <= r * r + 0.5)
    eval_band = band if eval_band is None else eval_band
    band_hits = per_cell(np.where(eval_band, hits, 0).sum(axis=2), "sum")
    band_passes = per_cell(np.where(eval_band, passes, 0).sum(axis=2), "sum")
    evidence = (band_passes >= min_passes) & (per_cell(pass_cols, "maxint") >= min_pass_scans)
    permeable = evidence & (band_hits <= max_hit_share * np.maximum(band_hits + band_passes, 1))
    top = per_cell(top_m, "max")
    # A low top only marks a low rock when the rays are actually stopped there, so the share is taken over
    # the voxels up to each column's top (air above a low rock would dilute it); a few low hits among many
    # passes are grass bases or ground roughness (EXP_VEG_001 exploration 4).
    under = band if under_top is None else under_top
    low_hits = per_cell(np.where(under, hits, 0).sum(axis=2), "sum")
    low_passes = per_cell(np.where(under, passes, 0).sum(axis=2), "sum")
    low_share = low_hits / np.maximum(low_hits + low_passes, 1)
    cover = ~rigid & permeable & ((top >= min_top_m) | ((low_share <= low_top_max_share) & (low_passes >= min_passes)))
    decided = rigid | evidence
    return rigid, cover, decided


class PermeableCover:
    """Rolling fine voxel window around the rover for the V1 cover rule, on the map's cell grid.

    The window (window_m square, z_span_m tall, voxel_m voxels) is aligned to the map cells and recentred
    when the rover moves recenter_m from its centre; counts in the overlap are kept. Each scan adds up to
    max_rays rays (random subset). classify() writes the window's cells into a persistent map grid
    (indexed [iy, ix] like the map) of UNSEEN / LETHAL / COVER / UNDECIDED: cells outside the window keep
    their last state, and a decided cell (LETHAL or COVER) never falls back to UNDECIDED (a cell that
    re-enters the window starts counting again)."""

    UNSEEN, LETHAL, COVER, UNDECIDED = 0, 1, 2, 3

    def __init__(self, map_origin: float, res: float, cells: int, window_m: float = 12.0, z_span_m: float = 3.0,
                 voxel_m: float = 0.05, step_m: float = 0.025, max_range_m: float = 10.0, max_rays: int = 4000,
                 recenter_m: float = 3.0, seed: int = 0):
        self.map_origin, self.res, self.cells = float(map_origin), float(res), int(cells)
        self.cell_vox = int(round(res / voxel_m))
        self.vox = self.res / self.cell_vox
        self.win_cells = int(round(window_m / res))
        self.nz = int(round(z_span_m / self.vox))
        self.step, self.max_range, self.max_rays = float(step_m), float(max_range_m), int(max_rays)
        self.recenter = float(recenter_m)
        self.rng = np.random.default_rng(seed)
        self.counter = None
        self.ix0 = self.iy0 = self.kz0 = 0  # window origin: map cell (x, y) and voxel z index (z = kz * vox)
        self.state = np.zeros((cells, cells), dtype=np.int8)

    def _origin(self):
        return (self.map_origin + self.ix0 * self.res, self.map_origin + self.iy0 * self.res, self.kz0 * self.vox)

    def _place(self, base_xyz):
        half = self.win_cells // 2
        ix = int(np.floor((base_xyz[0] - self.map_origin) / self.res)) - half
        iy = int(np.floor((base_xyz[1] - self.map_origin) / self.res)) - half
        ix = int(np.clip(ix, 0, max(self.cells - self.win_cells, 0)))
        iy = int(np.clip(iy, 0, max(self.cells - self.win_cells, 0)))
        kz = int(np.floor(base_xyz[2] / self.vox)) - self.nz // 2
        if self.counter is None:
            self.ix0, self.iy0, self.kz0 = ix, iy, kz
            size = (self.win_cells * self.res, self.win_cells * self.res, self.nz * self.vox)
            self.counter = RayVoxelCounter(self._origin(), size, self.vox, self.step, self.max_range)
            return
        cx = self.map_origin + (self.ix0 + half + 0.5) * self.res
        cy = self.map_origin + (self.iy0 + half + 0.5) * self.res
        cz = (self.kz0 + self.nz // 2) * self.vox
        if math.hypot(base_xyz[0] - cx, base_xyz[1] - cy) < self.recenter and abs(base_xyz[2] - cz) < self.recenter:
            return
        shift = ((ix - self.ix0) * self.cell_vox, (iy - self.iy0) * self.cell_vox, kz - self.kz0)
        for name in ("hits", "passes", "pass_cols"):
            old = getattr(self.counter, name)
            new = np.zeros_like(old)
            src = tuple(slice(max(s, 0), n + min(s, 0)) for s, n in zip(shift, old.shape))
            dst = tuple(slice(max(-s, 0), n - max(s, 0)) for s, n in zip(shift, old.shape))
            if all(a.stop > a.start for a in src):
                new[dst] = old[src]
            setattr(self.counter, name, new)
        self.ix0, self.iy0, self.kz0 = ix, iy, kz
        self.counter.origin = np.asarray(self._origin(), dtype=float)

    def add_scan(self, sensor_xyz, points_xyz, base_xyz):
        """One scan in map coordinates (after any height correction) with the base position."""
        self._place(base_xyz)
        pts = np.asarray(points_xyz, dtype=float)
        if len(pts) > self.max_rays:
            pts = pts[self.rng.choice(len(pts), self.max_rays, replace=False)]
        self.counter.add_scan(sensor_xyz, pts)

    def classify(self, ground: np.ndarray, band_low_m: float, band_high_m: float, eval_top_m: float = np.inf, **rule):
        """ground: (cells, cells) map ground height [iy, ix], nan unknown. Returns the persistent state grid
        after updating the window's cells that hold band observations."""
        if self.counter is None:
            return self.state
        w, cv = self.win_cells, self.cell_vox
        g = ground[self.iy0:self.iy0 + w, self.ix0:self.ix0 + w].T            # (x, y) cells
        g = np.repeat(np.repeat(g, cv, axis=0), cv, axis=1)[:, :, None]       # (x, y, 1) voxels
        zc = (self.kz0 + np.arange(self.nz) + 0.5) * self.vox
        with np.errstate(invalid="ignore"):
            height = zc[None, None, :] - g
            band = (height >= band_low_m) & (height < band_high_m)            # (x, y, z); nan ground -> False
            eval_band = band & (height < eval_top_m)
        hits, passes = self.counter.hits, self.counter.passes
        # the obstacle itself is confirmed by the map's own band rule; one fine hit places its top
        kz = np.where(band & (hits > 0), np.arange(self.nz)[None, None, :], -1).max(axis=2)
        top = np.where(kz >= 0, (self.kz0 + kz + 1) * self.vox - g[:, :, 0], np.nan)
        under_top = band & (np.arange(self.nz)[None, None, :] <= kz[:, :, None])
        _, cover, decided = cover_classify(hits, passes, self.counter.pass_cols, band, top, cv, eval_band, under_top,
                                           **rule)
        evidence = (np.where(band, hits + passes, 0).reshape(w, cv, w, cv, -1).sum(axis=(1, 3, 4)) > 0).T
        cover, decided = cover.T, decided.T
        rows, cols = slice(self.iy0, self.iy0 + w), slice(self.ix0, self.ix0 + w)
        old = self.state[rows, cols]
        kept = (old == self.LETHAL) | (old == self.COVER)
        new = np.where(decided, np.where(cover, self.COVER, self.LETHAL), np.where(kept, old, self.UNDECIDED))
        self.state[rows, cols] = np.where(evidence, new, old).astype(np.int8)
        return self.state


def plane_ground(height: np.ndarray, window: int, res: float, tol_m: float, passes: int = 3,
                 min_share: float = 0.3) -> np.ndarray:
    """Local ground as a robust plane z = a + b x + c y fitted over the window x window cells around each cell;
    returns a (the plane at the cell centre), nan where too few cells were observed.

    NAT_008: slope_limited_ground lets the ground rise tan(ground_max_slope) x one cell (0.168 m at 40 deg and
    0.2 m cells) from a neighbour, so a cell wholly covered by a 0.15-0.30 m stone is its own ground and the stone is
    caught only in cells it shares with the ground around it. A plane fitted to the neighbourhood follows ramps and
    hillsides like the slope-limited ground but stays under a stone: each pass drops cells more than tol_m above the
    previous pass's plane (stone tops) from the fit. height: lowest return per cell, nan/inf where unobserved."""
    ok = np.isfinite(height)
    z = np.where(ok, height, 0.0)
    r = window // 2
    k1 = np.ones(window)
    kx = np.arange(-r, r + 1, dtype=float) * res
    kxx = kx * kx

    def box(values, ky, kx_):
        # separable correlation: ky along rows (axis 0), kx_ along columns (axis 1)
        return correlate1d(correlate1d(values, ky, axis=0, mode="constant"), kx_, axis=1, mode="constant")

    w = ok.astype(float)
    a = np.full(height.shape, np.nan)
    for _ in range(max(1, passes)):
        s1, sx, sy = box(w, k1, k1), box(w, k1, kx), box(w, kx, k1)
        sxx, syy, sxy = box(w, k1, kxx), box(w, kxx, k1), box(w, kx, kx)
        wz = w * z
        b0, bx, by = box(wz, k1, k1), box(wz, k1, kx), box(wz, kx, k1)
        good = s1 >= max(6.0, min_share * window * window)
        m = np.stack([np.stack([s1, sx, sy], -1), np.stack([sx, sxx, sxy], -1), np.stack([sy, sxy, syy], -1)], -2)
        rhs = np.stack([b0, bx, by], -1)
        m[~good] = np.eye(3)
        rhs[~good] = 0.0
        # a collinear neighbourhood (a one-cell-wide strip) is singular: fall back to the mean there
        det = np.linalg.det(m)
        flat = good & (np.abs(det) < 1e-9 * np.maximum(s1, 1.0) ** 3 * res ** 4)
        m[flat] = np.eye(3)
        rhs[flat] = 0.0
        sol = np.linalg.solve(m, rhs[..., None])[..., 0]
        a = np.where(good, sol[..., 0], np.nan)
        a = np.where(flat, b0 / np.maximum(s1, 1e-9), a)
        w = (ok & (z - np.nan_to_num(a, nan=np.inf) < tol_m)).astype(float)  # no plane yet: keep the cell
    return a
