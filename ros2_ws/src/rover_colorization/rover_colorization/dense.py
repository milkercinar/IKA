"""Dense camera-resolution colour cloud from sparse LiDAR depth (R17, 2026-12-05).

Oğuzhan (2026-12-05, live demo): "yoğunluklu bir renklendirme olmamış". Painting only the LiDAR points leaves the
colour map as sparse as the LiDAR (Airy: 0.4 deg x ~0.95 deg; one camera pixel is ~0.06 deg). Here every camera
pixel (on a grid of `step` pixels) gets a range interpolated from the LiDAR points projected into that camera and is
back-projected along its ray with its own colour. Interpolation is local and conservative:

  * only pixels within `support_deg` of a projected LiDAR return get a range (no filling of sky or of big holes);
  * the range is the nearest-surface one: a min-filter (foreground wins, like the visibility depth buffer) followed
    by a median over the support window, so a pixel takes the range of the surface it lies on;
  * pixels on a depth discontinuity (window range spread > `edge_rel` x range) are dropped, so no "curtain" of
    invented points is drawn between a foreground object and the background;
  * masked pixels (the rover's own body, bodymask.py) are skipped.

Interpolated points are display/appearance data only: never a measured surface, a traversability input or a
ground-safety statement. The LiDAR stays the geometry source.
"""

from __future__ import annotations

import math

import numpy as np

from .camera import Camera


def pixel_deg(cam: Camera) -> float:
    """Angle of one pixel at the image centre (deg)."""
    return math.degrees(1.0 / cam.fx) if cam.model == "pinhole" else math.degrees(1.0 / cam.fx)


def sparse_range(cam: Camera, pts: np.ndarray, step: int, margin: float = 0.0):
    """Nearest range per grid cell (grid of step x step pixels) of the points projected into the camera; inf = none."""
    import cv2  # noqa: F401
    h, w = cam.height // step, cam.width // step
    uv, rng, inside = cam.project(pts, margin)
    D = np.full((h, w), np.inf, np.float32)
    i = np.nonzero(inside)[0]
    if len(i):
        u = np.clip((uv[i, 0] / step).astype(int), 0, w - 1)
        v = np.clip((uv[i, 1] / step).astype(int), 0, h - 1)
        np.minimum.at(D, (v, u), rng[i].astype(np.float32))
    return D


def complete(D: np.ndarray, radius_px: int, edge_rel: float = 0.06, edge_abs: float = 0.05,
             min_samples: int = 2):
    """Fill a sparse range grid locally. Returns the dense range grid (nan = no value) and the support count."""
    import cv2
    valid = np.isfinite(D)
    k = 2 * radius_px + 1
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    Dm = np.where(valid, D, 1e6).astype(np.float32)
    near = cv2.erode(Dm, ker)                        # nearest surface in the window (foreground wins)
    cnt = cv2.filter2D(valid.astype(np.float32), -1, ker.astype(np.float32), borderType=cv2.BORDER_CONSTANT)
    # samples belonging to that nearest surface: within the edge tolerance of the window minimum
    far = cv2.dilate(np.where(valid, D, 0.0).astype(np.float32), ker)
    out = np.where((cnt >= min_samples) & (near < 1e5), near, np.nan).astype(np.float32)
    spread = far - near
    edge = spread > edge_rel * near + edge_abs
    # On an edge keep only cells that are themselves close to a sample of the near surface (the foreground side):
    # a cell is foreground when its own small (3x3) window minimum equals the big window minimum.
    small = cv2.erode(Dm, np.ones((3, 3), np.uint8))
    fg = np.abs(small - near) <= edge_rel * near + edge_abs
    out[edge & ~fg] = np.nan
    # smooth along the surface: median of the filled values in a 5x5 window where not an edge
    filled = np.where(np.isfinite(out), out, 0).astype(np.float32)
    med = cv2.medianBlur(filled, 5)
    smooth = np.isfinite(out) & ~edge & (med > 0)
    out[smooth] = med[smooth]
    return out, cnt


def backproject(cam: Camera, R: np.ndarray, step: int):
    """(points in the LiDAR frame (M, 3), pixel uv (M, 2)) for every finite cell of a range grid."""
    v, u = np.nonzero(np.isfinite(R))
    uv = np.stack([u * step + (step - 1) / 2.0, v * step + (step - 1) / 2.0], 1).astype(float)
    d = cam.rays(uv) * R[v, u][:, None]
    T = cam.T_lidar_cam
    return d @ T[:3, :3].T + T[:3, 3], uv


def radius_for(cam: Camera, step: int, support_deg: float) -> int:
    return max(1, int(math.ceil(support_deg / (pixel_deg(cam) * step))))


def dense_points(pts: np.ndarray, cameras: dict, images: dict, step: int = 4, support_deg: float = 1.0,
                 masks: dict | None = None, max_range: float = 40.0, edge_rel: float = 0.06):
    """Dense coloured points from every camera: (xyz (M, 3) LiDAR frame, rgb uint8 (M, 3), camera index (M,)).

    Where cameras overlap, each pixel ray is kept once per camera; the caller may voxel-merge the result."""
    out_p, out_c, out_k = [], [], []
    for k, (name, cam) in enumerate(cameras.items()):
        if name not in images:
            continue
        img = images[name]
        D = sparse_range(cam, pts, step)
        R, _ = complete(D, radius_for(cam, step, support_deg), edge_rel=edge_rel)
        R[R > max_range] = np.nan
        if masks is not None and masks.get(name) is not None:
            m = masks[name][(step // 2)::step, (step // 2)::step][:R.shape[0], :R.shape[1]]
            R[m] = np.nan
        if cam.model != "pinhole":                   # outside the fisheye image circle
            v, u = np.mgrid[0:R.shape[0], 0:R.shape[1]]
            th = cam.pixel_theta(np.stack([u.ravel() * step, v.ravel() * step], 1)).reshape(u.shape)
            R[th > cam.max_theta] = np.nan
        p, uv = backproject(cam, R, step)
        ui = np.clip(np.round(uv[:, 0]).astype(int), 0, img.shape[1] - 1)
        vi = np.clip(np.round(uv[:, 1]).astype(int), 0, img.shape[0] - 1)
        col = img[vi, ui, :3]
        ok = col.sum(1) > 0                          # black = outside a composed fisheye / no image
        out_p.append(p[ok])
        out_c.append(col[ok])
        out_k.append(np.full(int(ok.sum()), k))
    if not out_p:
        return np.zeros((0, 3)), np.zeros((0, 3), np.uint8), np.zeros(0, int)
    return np.concatenate(out_p), np.concatenate(out_c).astype(np.uint8), np.concatenate(out_k)


def holdout_error(cam: Camera, pts_in: np.ndarray, pts_out: np.ndarray, step: int, support_deg: float,
                  edge_rel: float = 0.06, mask=None):
    """Depth completion check: complete from pts_in, compare with the held-out points pts_out that are the nearest
    surface at their own grid cell. Returns (abs range errors of the covered held-out points, covered share)."""
    D = sparse_range(cam, pts_in, step)
    R, _ = complete(D, radius_for(cam, step, support_deg), edge_rel=edge_rel)
    T = sparse_range(cam, pts_out, step)              # held-out nearest surface per cell
    ok = np.isfinite(T)
    if mask is not None:
        m = mask[(step // 2)::step, (step // 2)::step][:T.shape[0], :T.shape[1]]
        ok &= ~m
    cov = ok & np.isfinite(R)
    err = np.abs(R[cov] - T[cov])
    return err, float(cov.sum() / max(ok.sum(), 1))


def mesh_range(cam: Camera, pts: np.ndarray, step: int, edge_abs: float = 0.3, edge_rel: float = 0.1,
               margin: float = 0.0, up=None, flat_deg: float = 20.0, flat_max_edge: float = 3.0):
    """Range grid by linear interpolation inside a triangulation of the LiDAR points the camera actually sees.

    The visible points (visibility depth buffer, colorize.visible) are triangulated in image space (Delaunay);
    a triangle is used only if its longest 3D edge is at most edge_abs + edge_rel x its mean range, so triangles
    that bridge a foreground object and the background (or span a large unsampled gap) leave a hole instead of an
    invented surface. With `up` (the base z axis in the LiDAR frame) a triangle within flat_deg of level may be
    longer, up to flat_max_edge: ground rings lie metres apart at a grazing angle while a curtain between an object
    and the background is steep. Each grid pixel inside a kept triangle gets the barycentric range of its corners."""
    from scipy.spatial import Delaunay
    from .colorize import visible
    h, w = cam.height // step, cam.width // step
    R = np.full((h, w), np.nan, np.float32)
    uv, vis = visible(cam, pts, margin=margin)
    idx = np.nonzero(vis)[0]
    if len(idx) < 3:
        return R
    uvv, P = uv[idx], pts[idx]
    rng = np.linalg.norm(cam.to_camera(P), axis=1)
    tri = Delaunay(uvv)
    s = tri.simplices
    e = np.stack([np.linalg.norm(P[s[:, a]] - P[s[:, b]], axis=1) for a, b in ((0, 1), (1, 2), (2, 0))], 1).max(1)
    keep = e <= edge_abs + edge_rel * rng[s].mean(1)
    if up is not None:
        n = np.cross(P[s[:, 1]] - P[s[:, 0]], P[s[:, 2]] - P[s[:, 0]])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        flat = np.abs(n @ np.asarray(up, float)) >= math.cos(math.radians(flat_deg))
        keep |= flat & (e <= flat_max_edge)
    gv, gu = np.mgrid[0:h, 0:w]
    q = np.stack([gu.ravel() * step + (step - 1) / 2.0, gv.ravel() * step + (step - 1) / 2.0], 1)
    sid = tri.find_simplex(q)
    ok = sid >= 0
    ok[ok] = keep[sid[ok]]
    if not ok.any():
        return R
    T = tri.transform[sid[ok]]
    b2 = np.einsum("nij,nj->ni", T[:, :2, :], q[ok] - T[:, 2, :])
    bary = np.concatenate([b2, 1 - b2.sum(1, keepdims=True)], 1)
    r = (rng[s[sid[ok]]] * bary).sum(1)
    R.ravel()[np.nonzero(ok)[0]] = r
    return R


def dense_points_mesh(pts: np.ndarray, cameras: dict, images: dict, step: int = 4, masks: dict | None = None,
                      max_range: float = 40.0, edge_abs: float = 0.3, edge_rel: float = 0.1, up=None,
                      flat_deg: float = 20.0, flat_max_edge: float = 3.0):
    """Like dense_points, with the triangulation range (mesh_range)."""
    out_p, out_c, out_k = [], [], []
    for k, (name, cam) in enumerate(cameras.items()):
        if name not in images:
            continue
        img = images[name]
        R = mesh_range(cam, pts, step, edge_abs, edge_rel, up=up, flat_deg=flat_deg, flat_max_edge=flat_max_edge)
        R[R > max_range] = np.nan
        if masks is not None and masks.get(name) is not None:
            m = masks[name][(step // 2)::step, (step // 2)::step][:R.shape[0], :R.shape[1]]
            R[m] = np.nan
        p, uv = backproject(cam, R, step)
        ui = np.clip(np.round(uv[:, 0]).astype(int), 0, img.shape[1] - 1)
        vi = np.clip(np.round(uv[:, 1]).astype(int), 0, img.shape[0] - 1)
        col = img[vi, ui, :3]
        ok = col.sum(1) > 0
        out_p.append(p[ok])
        out_c.append(col[ok])
        out_k.append(np.full(int(ok.sum()), k))
    if not out_p:
        return np.zeros((0, 3)), np.zeros((0, 3), np.uint8), np.zeros(0, int)
    return np.concatenate(out_p), np.concatenate(out_c).astype(np.uint8), np.concatenate(out_k)


def holdout_error_mesh(cam: Camera, pts_in: np.ndarray, pts_out: np.ndarray, step: int, edge_abs: float = 0.3,
                       edge_rel: float = 0.1, mask=None, up=None, flat_deg: float = 20.0, flat_max_edge: float = 3.0):
    """holdout_error for mesh_range."""
    R = mesh_range(cam, pts_in, step, edge_abs, edge_rel, up=up, flat_deg=flat_deg, flat_max_edge=flat_max_edge)
    T = sparse_range(cam, pts_out, step)
    ok = np.isfinite(T)
    if mask is not None:
        m = mask[(step // 2)::step, (step // 2)::step][:T.shape[0], :T.shape[1]]
        ok &= ~m
    cov = ok & np.isfinite(R)
    return np.abs(R[cov] - T[cov]), float(cov.sum() / max(ok.sum(), 1))


def grid_triangles(scan: np.ndarray, edge_abs: float = 0.3, edge_rel: float = 0.1, up=None, flat_deg: float = 20.0,
                   flat_max_edge: float = 3.0, wrap: bool = True, level_tol: float | None = None):
    """Triangles of an organized scan (rings x columns x 3, NaN = no return): every ring/column quad gives two,
    kept by the same edge rule as mesh_range. Returns (vertices (V, 3), triangles (T, 3) vertex indices).
    level_tol (m, EXP_COLOR_018): judge "level" by every edge's slope, |dh| <= tan(flat_deg) x horizontal length +
    level_tol, instead of by the triangle normal. The dome LiDAR sees the ground ahead near its axis: columns ~1 cm
    apart, rings 0.7-2 m apart, so ground triangles are slivers whose normal the range noise tilts by 35-40 deg on
    level ground and two thirds of them were dropped (holes in the colour 5-10 m out). None: the normal test."""
    R, C, _ = scan.shape
    V = scan.reshape(-1, 3)
    ok = np.isfinite(V).all(1)
    i, j = np.mgrid[0:R - 1, 0:C if wrap else C - 1]
    j1 = (j + 1) % C
    a, b, c, d = i * C + j, i * C + j1, (i + 1) * C + j, (i + 1) * C + j1
    tris = np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([b, d, c], -1).reshape(-1, 3)])
    tris = tris[ok[tris].all(1)]
    P = np.where(ok[:, None], V, 0.0)
    e = np.stack([np.linalg.norm(P[tris[:, x]] - P[tris[:, y]], axis=1) for x, y in ((0, 1), (1, 2), (2, 0))], 1).max(1)
    rng = np.linalg.norm(P[tris], axis=2).mean(1)
    keep = e <= edge_abs + edge_rel * rng
    if up is not None and level_tol is not None:
        u = np.asarray(up, float)
        u = u / np.linalg.norm(u)
        level = np.ones(len(tris), bool)
        for x, y in ((0, 1), (1, 2), (2, 0)):
            dv = P[tris[:, x]] - P[tris[:, y]]
            dh = dv @ u
            level &= np.abs(dh) <= math.tan(math.radians(flat_deg)) * np.linalg.norm(dv - np.outer(dh, u), axis=1) \
                + level_tol
        keep |= level & (e <= flat_max_edge)
    elif up is not None:
        n = np.cross(P[tris[:, 1]] - P[tris[:, 0]], P[tris[:, 2]] - P[tris[:, 0]])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        keep |= (np.abs(n @ np.asarray(up, float)) >= math.cos(math.radians(flat_deg))) & (e <= flat_max_edge)
    return P, tris[keep]


def render_range(cam: Camera, P: np.ndarray, tris: np.ndarray, step: int, max_box: int = 64):
    """Range image (grid of step x step pixels, nan = no surface) of a triangle mesh seen by the camera: every grid
    pixel centre inside a projected triangle takes its barycentric range; the nearest triangle wins (depth buffer).
    Vectorised: candidate pixels of each triangle's bounding box are enumerated at once (boxes over max_box^2 grid
    pixels are skipped: only triangles right at the lens are that large)."""
    h, w = cam.height // step, cam.width // step
    uv, rng, inside = cam.project(P)
    front = cam.to_camera(P)[:, 2] > 0.05 if cam.model == "pinhole" else rng > 0.05
    t = tris[front[tris].all(1)]
    if cam.model != "pinhole":
        t = t[inside[t].any(1)]
    g = (uv - (step - 1) / 2.0) / step                     # grid coordinates: pixel centres at integers
    tg = g[t]                                              # (T, 3, 2)
    x0 = np.clip(np.ceil(tg[:, :, 0].min(1)), 0, w - 1).astype(int)
    x1 = np.clip(np.floor(tg[:, :, 0].max(1)), 0, w - 1).astype(int)
    y0 = np.clip(np.ceil(tg[:, :, 1].min(1)), 0, h - 1).astype(int)
    y1 = np.clip(np.floor(tg[:, :, 1].max(1)), 0, h - 1).astype(int)
    bw, bh = x1 - x0 + 1, y1 - y0 + 1
    valid = (tg[:, :, 0].max(1) >= 0) & (tg[:, :, 0].min(1) <= w - 1) & (tg[:, :, 1].max(1) >= 0) & \
            (tg[:, :, 1].min(1) <= h - 1) & (bw > 0) & (bh > 0) & (bw * bh <= max_box * max_box)
    t, tg, x0, y0, bw, bh = t[valid], tg[valid], x0[valid], y0[valid], bw[valid], bh[valid]
    out = np.full((h, w), np.nan, np.float32)
    if not len(t):
        return out
    # barycentric: lambda = M^-1 (p - v2)
    v0, v1, v2 = tg[:, 0], tg[:, 1], tg[:, 2]
    m = np.stack([v0 - v2, v1 - v2], axis=2)                # (T, 2, 2) columns
    det = m[:, 0, 0] * m[:, 1, 1] - m[:, 0, 1] * m[:, 1, 0]
    good = np.abs(det) > 1e-12
    n = (bw * bh) * good
    total = int(n.sum())
    if total == 0:
        return out
    rep = np.repeat(np.arange(len(t)), n)
    k = np.arange(total) - np.repeat(np.cumsum(n) - n, n)
    px = x0[rep] + k % bw[rep]
    py = y0[rep] + k // bw[rep]
    dx, dy = px - v2[rep, 0], py - v2[rep, 1]
    inv = 1.0 / det[rep]
    l0 = (m[rep, 1, 1] * dx - m[rep, 0, 1] * dy) * inv
    l1 = (-m[rep, 1, 0] * dx + m[rep, 0, 0] * dy) * inv
    l2 = 1.0 - l0 - l1
    eps = -1e-6
    ins = (l0 >= eps) & (l1 >= eps) & (l2 >= eps)
    rt = rng[t]
    r = l0 * rt[rep, 0] + l1 * rt[rep, 1] + l2 * rt[rep, 2]
    idx, r = (py * w + px)[ins], r[ins]
    order = np.lexsort((r, idx))                           # by pixel, nearest first
    idx, r = idx[order], r[order]
    first = np.ones(len(idx), bool)
    first[1:] = idx[1:] != idx[:-1]
    out.ravel()[idx[first]] = r[first]
    return out


def dense_points_grid(scan: np.ndarray, cameras: dict, images: dict, step: int = 4, masks: dict | None = None,
                      max_range: float = 40.0, **tri_kw):
    """dense_points with the organized-scan mesh (grid_triangles + render_range): no triangulation needed."""
    P, tris = grid_triangles(scan, **tri_kw)
    out_p, out_c, out_k = [], [], []
    for k, (name, cam) in enumerate(cameras.items()):
        if name not in images:
            continue
        img = images[name]
        R = render_range(cam, P, tris, step)
        R[R > max_range] = np.nan
        if masks is not None and masks.get(name) is not None:
            mm = masks[name][(step // 2)::step, (step // 2)::step][:R.shape[0], :R.shape[1]]
            R[mm] = np.nan
        if cam.model != "pinhole":
            v, u = np.mgrid[0:R.shape[0], 0:R.shape[1]]
            th = cam.pixel_theta(np.stack([u.ravel() * step, v.ravel() * step], 1)).reshape(u.shape)
            R[th > cam.max_theta] = np.nan
        p, uv = backproject(cam, R, step)
        ui = np.clip(np.round(uv[:, 0]).astype(int), 0, img.shape[1] - 1)
        vi = np.clip(np.round(uv[:, 1]).astype(int), 0, img.shape[0] - 1)
        col = img[vi, ui, :3]
        ok = col.sum(1) > 0
        out_p.append(p[ok])
        out_c.append(col[ok])
        out_k.append(np.full(int(ok.sum()), k))
    if not out_p:
        return np.zeros((0, 3)), np.zeros((0, 3), np.uint8), np.zeros(0, int)
    return np.concatenate(out_p), np.concatenate(out_c).astype(np.uint8), np.concatenate(out_k)


def holdout_error_grid(cam: Camera, scan: np.ndarray, step: int, mask=None, **tri_kw):
    """Hold-out check for the grid mesh: mesh of the even rings, compared with the odd rings (nearest surface)."""
    P, tris = grid_triangles(scan[0::2], **tri_kw)
    R = render_range(cam, P, tris, step)
    B = scan[1::2].reshape(-1, 3)
    T = sparse_range(cam, B[np.isfinite(B).all(1)], step)
    ok = np.isfinite(T)
    if mask is not None:
        mm = mask[(step // 2)::step, (step // 2)::step][:T.shape[0], :T.shape[1]]
        ok &= ~mm
    cov = ok & np.isfinite(R)
    return np.abs(R[cov] - T[cov]), float(cov.sum() / max(ok.sum(), 1))


def coverage_mesh(scan: np.ndarray, cameras: dict, step: int = 2, masks: dict | None = None, margin: float = 0.02,
                  tol_abs: float = 0.10, tol_rel: float = 0.03, **tri_kw):
    """Which LiDAR points of an organized scan can a camera colour? (flat bool over scan.reshape(-1, 3); False for
    NaN returns.) A point counts when some camera images it (inside, margin, not on the body mask) and the scan
    mesh rendered into that camera is not nearer than the point at its pixel (tol_abs + tol_rel * range): the mesh
    is the occluder, so far ground seen at a grazing angle is not hidden by splats of nearer points."""
    P, tris = grid_triangles(scan, **tri_kw)
    flat = scan.reshape(-1, 3)
    fin = np.isfinite(flat).all(1)
    pts = flat[fin]
    seen = np.zeros(len(pts), bool)
    for name, cam in cameras.items():
        uv, rng, inside = cam.project(pts, margin)
        R = render_range(cam, P, tris, step)
        gi = np.clip(np.floor(uv[:, 1] / step).astype(int), 0, R.shape[0] - 1)
        gj = np.clip(np.floor(uv[:, 0] / step).astype(int), 0, R.shape[1] - 1)
        r_mesh = np.where(inside, R[gi, gj], np.nan)
        ok = inside & ~(r_mesh < rng - (tol_abs + tol_rel * rng))       # NaN mesh: nothing in front
        if masks is not None and masks.get(name) is not None:
            m = masks[name]
            vi = np.clip(np.round(uv[:, 1]).astype(int), 0, m.shape[0] - 1)
            ui = np.clip(np.round(uv[:, 0]).astype(int), 0, m.shape[1] - 1)
            ok &= ~m[vi, ui]
        seen |= ok
    out = np.zeros(len(flat), bool)
    out[fin] = seen
    return out


# --- EXP_COLOR_017 (2026-12-07): uniform surface colour -------------------------------------------------------------
# Owner (2026-12-07 live demo): "beyaz boşluklar var, renklendirme dokusu çok kötü ve anlamsız, seyrek". One coloured
# point per camera pixel (dense_points_grid) is dense next to the rover but leaves stripes on far ground (a pixel
# step covers decimetres of ground at a grazing angle), and pixels at an object's silhouette took the sky behind it.
# Here the scan mesh is sampled uniformly in 3D (about one point per `spacing`), each sample is coloured from the
# camera that sees it nearest its image centre (visibility against the mesh rendered into that camera), and samples
# within `erode` grid cells of a silhouette or depth jump are not coloured by that camera.


def unreliable(R: np.ndarray, rel: float = 0.05, abs_m: float = 0.1, k: int = 1) -> np.ndarray:
    """Range-grid cells within k cells of a depth jump or of a cell without surface (silhouette against the sky,
    body mask): their pixels may show the other side. A jump is a large second difference of the range along a row
    or a column (> rel * range + abs_m): ground seen at a grazing angle changes range fast but smoothly and is kept
    (a plain 3x3 range spread flagged every ground cell beyond ~3 m of a wide camera)."""
    import cv2
    nan = ~np.isfinite(R)
    Rf = np.where(nan, 0.0, R).astype(np.float64)
    jump = np.zeros(R.shape, bool)
    tol = rel * Rf + abs_m
    d2 = np.abs(Rf[:, :-2] + Rf[:, 2:] - 2.0 * Rf[:, 1:-1])
    ok = ~(nan[:, :-2] | nan[:, 2:] | nan[:, 1:-1])
    jump[:, 1:-1] |= ok & (d2 > tol[:, 1:-1])
    d2 = np.abs(Rf[:-2] + Rf[2:] - 2.0 * Rf[1:-1])
    ok = ~(nan[:-2] | nan[2:] | nan[1:-1])
    jump[1:-1] |= ok & (d2 > tol[1:-1])
    bad = (jump | nan).astype(np.uint8)
    if k > 0:
        bad = cv2.dilate(bad, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1)))
    return bad.astype(bool)


def sample_triangles(P: np.ndarray, tris: np.ndarray, spacing: float, max_n: int = 60, with_index: bool = False):
    """Points on every triangle about `spacing` apart (barycentric grid with n = ceil(longest edge / spacing)
    steps); a triangle shorter than `spacing` gives its centroid. (M, 3), and with_index the triangle of each."""
    if not len(tris):
        return (np.zeros((0, 3)), np.zeros(0, int)) if with_index else np.zeros((0, 3))
    A, B, C = P[tris[:, 0]], P[tris[:, 1]], P[tris[:, 2]]
    L = np.max(np.stack([np.linalg.norm(A - B, axis=1), np.linalg.norm(B - C, axis=1),
                         np.linalg.norm(C - A, axis=1)], 1), 1)
    n = np.clip(np.ceil(L / spacing - 1e-9).astype(int), 0, max_n)
    n[L < spacing] = 0
    ids = np.arange(len(tris))
    out, idx = [(A[n == 0] + B[n == 0] + C[n == 0]) / 3.0], [ids[n == 0]]
    for k in np.unique(n[n > 0]):
        m = n == k
        i, j = np.mgrid[0:k + 1, 0:k + 1]
        ok = i + j <= k
        u, v = i[ok] / k, j[ok] / k
        a, b, c = A[m], B[m], C[m]
        out.append((a[:, None, :] + u[None, :, None] * (b - a)[:, None, :]
                    + v[None, :, None] * (c - a)[:, None, :]).reshape(-1, 3))
        idx.append(np.repeat(ids[m], len(u)))
    pts = np.concatenate(out)
    return (pts, np.concatenate(idx)) if with_index else pts


def surface_points(scan: np.ndarray, cameras: dict, images: dict, step: int = 2, masks: dict | None = None,
                   spacing: float = 0.04, max_range: float = 30.0, max_range_level: float = 25.0, erode: int = 2,
                   vis_rel: float = 0.03, vis_abs: float = 0.05, **tri_kw):
    """Uniformly sampled coloured surface of an organized scan: (xyz (M, 3) LiDAR frame, rgb uint8 (M, 3),
    range (M,)). Only triangles whose centre is within max_range are sampled, level ones (normal within 30 deg of
    tri_kw['up']) only within max_range_level: far ground is seen at a grazing angle and coarsely, while trees and
    walls far away still show. Uncoloured samples are dropped."""
    from .colorize import sample as bilinear
    P, tris = grid_triangles(scan, **tri_kw)
    if len(tris):
        r = np.linalg.norm(P[tris].mean(1), axis=1)
        limit = np.full(len(tris), max_range)
        if tri_kw.get("up") is not None:
            n = np.cross(P[tris[:, 1]] - P[tris[:, 0]], P[tris[:, 2]] - P[tris[:, 0]])
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
            limit[np.abs(n @ np.asarray(tri_kw["up"], float)) >= math.cos(math.radians(30.0))] = max_range_level
        tris = tris[r <= limit]
    S, tri_of = sample_triangles(P, tris, spacing, with_index=True)
    cen = P[tris].mean(1) if len(tris) else np.zeros((0, 3))
    best = np.full(len(S), -1.0)
    rgb = np.zeros((len(S), 3))
    for name, cam in cameras.items():
        if name not in images or not len(S):
            continue
        R = render_range(cam, P, tris, step)
        if masks is not None and masks.get(name) is not None:
            R[masks[name][(step // 2)::step, (step // 2)::step][:R.shape[0], :R.shape[1]]] = np.nan
        if cam.model != "pinhole":
            v, u = np.mgrid[0:R.shape[0], 0:R.shape[1]]
            th = cam.pixel_theta(np.stack([u.ravel() * step, v.ravel() * step], 1)).reshape(u.shape)
            R[th > cam.max_theta] = np.nan
        if erode > 0:
            R[unreliable(R, k=erode)] = np.nan
        # only samples of triangles near this camera's image (a corner or the centre inside the image with a
        # margin): each sample is in 1-3 of the 10 faces, so the rest is not projected
        _, _, v_in = cam.project(P, -0.1)
        _, _, c_in = cam.project(cen, -0.1)
        sel = np.nonzero((v_in[tris].any(1) | c_in)[tri_of])[0]
        if not len(sel):
            continue
        uv, rng, inside = cam.project(S[sel], 0.0)
        gi = np.clip((uv[:, 1] / step).astype(int), 0, R.shape[0] - 1)
        gj = np.clip((uv[:, 0] / step).astype(int), 0, R.shape[1] - 1)
        rr = np.where(inside, R[gi, gj], np.nan)
        vis = inside & (np.abs(rr - rng) <= vis_rel * rng + vis_abs)
        w = np.where(vis, cam.center_weight(uv), -1.0)
        take = w > best[sel]
        if take.any():
            rgb[sel[take]] = bilinear(images[name], uv[take])
            best[sel[take]] = w[take]
    ok = best >= 0
    col = np.clip(np.round(rgb[ok]), 0, 255).astype(np.uint8)
    keep = col.sum(1) > 0                                  # black = outside a composed fisheye / no image
    p = S[ok][keep]
    return p, col[keep], np.linalg.norm(p, axis=1)


def view_weight(rng: np.ndarray, near: float = 0.6, full: float = 1.2, far: float = 4.0) -> np.ndarray:
    """Fusion weight of a colour seen at range rng: small right at the body (its edges and the steepest look-down),
    1 from `full` to `far`, then falling as (far / range)^2 (a far pixel covers more ground and grazes it), so the
    sharpest, nearest views dominate a voxel's colour (EXP_COLOR_017: plateau texture correlation 0.757 with a
    3-8 m plateau, 0.796 with 1.2-4 m)."""
    rng = np.asarray(rng, float)
    ramp = np.clip((rng - near) / max(full - near, 1e-6), 0.05, 1.0)
    return ramp * np.minimum(1.0, (far / np.maximum(rng, 1e-6)) ** 2)
