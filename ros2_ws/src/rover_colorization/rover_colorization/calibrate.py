"""LiDAR-camera extrinsic refinement by edge alignment (R17.4, the calibration tool's automatic fine step).

Targetless: LiDAR depth discontinuities (a point much nearer than its neighbour on the same scan ring, i.e. an
object's silhouette) should land on image edges. The cost is the mean, truncated distance from each projected
LiDAR edge point to the nearest image edge (distance transform of a Canny edge map). A 6-DoF correction (three
small rotations, three translations) is searched coarse-to-fine from the initial guess (CAD/mount drawing or the
user's slider setting). The same cost is the live "alignment score" the GUI shows while the user adjusts.

Rig step (refine_rig): edge alignment is reliable only where the LiDAR sees many silhouettes near the camera; low
corner cameras over flat ground drifted to 2.5-3.9 deg (EXP_COLOR_002). Cameras with a sharp edge minimum become
anchors, the others are refined photometrically against the colours the anchors give the shared points, and a
camera with no evidence either way keeps its starting pose ("unobservable").

Position (refine_rig position=True): a 5 cm mount error costs 3-6.5 colour-accuracy points that rotation alone
cannot recover (EXP_COLOR_005). Anchors then also free their translation in a second edge search from the
rotation result (edges at many depths separate translation from rotation), and the other cameras are refined
photometrically in six degrees of freedom against those anchors. Experimental, off by default and not adopted
(EXP_COLOR_006): it helps only with near structure (colour yard 8/18 -> 16/18 runs in margin at 5 cm), on the
open drive scene the translation is not observable and drifts (5-8 cm left, up to 15 cm), and with no mount error
it costs up to 1.7 points. Know the mount position to <= 2 cm instead (EXP_COLOR_005).
"""

from __future__ import annotations

import math

import numpy as np

from .camera import Camera, rpy_matrix, transform


def lidar_edges(pts_rings: np.ndarray, jump_m: float = 0.3, rel: float = 0.1,
                max_range_m: float | None = None, half_step: bool = True, T_base_lidar: np.ndarray | None = None,
                self_box_xy=None) -> np.ndarray:
    """Silhouette points of an organized scan (rings x columns x 3, nan = no return): the nearer side of each
    range jump along a ring.

    half_step: the true silhouette lies between the last beam on the object and the first beam past it, so the
    point is moved half a column outward (same range). Without it the silhouette sits on average half a beam
    step inside every object: EXP_COLOR_002 exploration, fisheye error floor 0.6 -> 0.45 deg, ring 0.5 -> 0.27 deg.
    self_box_xy ((x0, x1), (y0, y1) in base_link, with T_base_lidar): silhouettes on the rover's own body (the
    lidar_self_filter box) are dropped; they are the edge of the LiDAR's self-occlusion, not of the scene, and
    made a downward camera a confident but wrong anchor (EXP_COLOR_002 attempt 3).
    max_range_m: farther points are dropped. Off by default: in EXP_COLOR_002 exploration a 12 m cap helped
    some cameras and hurt others (sparse edges make the search unstable)."""
    r = np.linalg.norm(pts_rings, axis=2)
    out = []
    for shift in (1, -1):
        nb = np.roll(r, shift, axis=1)
        jump = ((nb - r) > np.maximum(jump_m, rel * r)) | (np.isfinite(r) & ~np.isfinite(nb))
        jump &= np.isfinite(r)
        if max_range_m is not None:
            jump &= r <= max_range_m
        p = pts_rings[jump]
        if half_step and len(p):
            q = np.roll(pts_rings, -shift, axis=1)[jump]          # the neighbour on the object's side
            ok = np.isfinite(q).all(1)
            d = p / np.linalg.norm(p, axis=1, keepdims=True)
            dq = np.where(ok[:, None], q, p)
            dq = dq / np.linalg.norm(dq, axis=1, keepdims=True)
            nd = d + 0.5 * (d - dq)
            p = nd / np.linalg.norm(nd, axis=1, keepdims=True) * np.linalg.norm(p, axis=1, keepdims=True)
        out.append(p)
    e = np.concatenate(out) if out else np.zeros((0, 3))
    if half_step is False:
        e = np.unique(e, axis=0)                                    # a thin object is an edge on both sides
    if self_box_xy is not None and T_base_lidar is not None and len(e):
        b = e @ T_base_lidar[:3, :3].T + T_base_lidar[:3, 3]
        (x0, x1), (y0, y1) = self_box_xy
        e = e[~((b[:, 0] >= x0) & (b[:, 0] <= x1) & (b[:, 1] >= y0) & (b[:, 1] <= y1))]
    return e


def edge_distance(image: np.ndarray, low: int = 50, high: int = 150, mask=None) -> np.ndarray:
    """Distance (px) to the nearest image edge. With a body mask (bodymask.py), edges on the rover itself and on
    its silhouette are dropped: the LiDAR does not see the rover, so they only pull the fit away."""
    import cv2
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY) if image.ndim == 3 else image
    edges = cv2.Canny(gray, low, high)
    if mask is not None:
        grown = cv2.dilate(mask.astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
        edges[grown] = 0
    return cv2.distanceTransform(255 - edges, cv2.DIST_L2, 3)


def alignment_cost(cam: Camera, edge_pts: np.ndarray, dist: np.ndarray, trunc_px: float = 20.0,
                   margin: float = 0.02, mask=None) -> float:
    """Mean truncated pixel distance of projected LiDAR edges to image edges (lower is better); uses only points
    in the image. Fewer than 30 such points scores trunc_px (no evidence)."""
    uv, _, inside = cam.project(edge_pts, margin)
    if inside.sum() < 30:
        return trunc_px
    u = np.clip(np.round(uv[inside, 0]).astype(int), 0, cam.width - 1)
    v = np.clip(np.round(uv[inside, 1]).astype(int), 0, cam.height - 1)
    if mask is not None:                       # LiDAR edges hidden behind the rover in this camera
        keep = ~mask[v, u]
        if keep.sum() < 30:
            return trunc_px
        u, v = u[keep], v[keep]
    return float(np.mean(np.minimum(dist[v, u], trunc_px)))


def perturb(T: np.ndarray, rot_deg, trans_m) -> np.ndarray:
    """Apply a correction in the camera's own optical frame: rotation (rx, ry, rz deg) and translation (m)."""
    D = transform(rpy_matrix(*np.radians(rot_deg)), trans_m)
    return T @ D


def refine(cam: Camera, edge_pts: np.ndarray, image: np.ndarray, rot_range_deg: float = 4.0,
           trans_range_m: float = 0.06, rounds: int = 6, dof: str = "rot", mask=None):
    """Coordinate search over the correction parameters, halving the step each round.

    dof "rot" (default) corrects only the three rotations: a few centimetres of mount translation shift colours
    far less than a degree does, and from edges alone translation trades off against rotation (a synthetic test
    with both free made the angle worse while the edge cost fell). Translation comes from the mount drawing;
    "all" frees it too. Returns (refined camera, initial cost, final cost)."""
    dist = edge_distance(image, mask=mask)
    x = np.zeros(6)
    cost = lambda p: alignment_cost(cam.with_extrinsic(perturb(cam.T_lidar_cam, p[:3], p[3:])), edge_pts, dist,
                                    mask=mask)
    c0 = best = cost(x)
    step = np.array([rot_range_deg / 2] * 3 + [trans_range_m / 2] * 3)
    for _ in range(rounds):
        improved = True
        while improved:
            improved = False
            for i in (range(3) if dof == "rot" else range(6)):
                for s in (-1.0, 1.0):
                    y = x.copy()
                    y[i] += s * step[i]
                    if abs(y[i]) > (rot_range_deg if i < 3 else trans_range_m) * 2:
                        continue
                    c = cost(y)
                    if c < best - 1e-6:
                        x, best, improved = y, c, True
        step /= 2
    return cam.with_extrinsic(perturb(cam.T_lidar_cam, x[:3], x[3:])), c0, best


def edge_quality(cam: Camera, edge_pts: np.ndarray, dist: np.ndarray, cost: float, mask=None,
                 probe_deg: float = 0.5) -> float:
    """How well the edge cost pins this camera down: mean cost rise for a probe_deg turn about each optical
    axis (both signs), divided by the cost at the optimum. A sharp, low minimum (cameras near the LiDAR that
    see many silhouettes) scores high; a flat, high one (low corner cameras over mostly flat ground, whose image
    edges are colour edges the LiDAR cannot see) scores low (EXP_COLOR_002 attempt 2: good 0.08-0.15, failed
    0.03-0.05)."""
    rises = []
    for i in range(3):
        for s in (-1.0, 1.0):
            d = np.zeros(3)
            d[i] = s * probe_deg
            moved = cam.with_extrinsic(perturb(cam.T_lidar_cam, d, [0, 0, 0]))
            rises.append(alignment_cost(moved, edge_pts, dist, mask=mask) - cost)
    return float(np.mean(rises) / max(cost, 1e-6))


def photometric_cost(cam: Camera, pts: np.ndarray, ref_rgb: np.ndarray, image: np.ndarray, mask=None,
                     margin: float = 0.02) -> float:
    """Mean absolute RGB difference between this camera's (blurred) image at the projected points and the
    reference colours of the same points (taken from other, trusted cameras); fewer than 200 points: inf."""
    from .colorize import sample
    uv, _, inside = cam.project(pts, margin)
    if inside.sum() < 200:
        return float("inf")
    uv, ref = uv[inside], ref_rgb[inside]
    if mask is not None:
        u = np.clip(np.round(uv[:, 0]).astype(int), 0, cam.width - 1)
        v = np.clip(np.round(uv[:, 1]).astype(int), 0, cam.height - 1)
        keep = ~mask[v, u]
        uv, ref = uv[keep], ref[keep]
    return float(np.mean(np.abs(sample(image, uv) - ref)))


def photometric_refine(cam: Camera, pts: np.ndarray, ref_rgb: np.ndarray, have_ref: np.ndarray, image: np.ndarray,
                       mask=None, sigmas=(6.0, 3.0, 1.5, 0.0), steps=(1.0, 0.5, 0.25, 0.125), range_deg: float = 4.0,
                       trans_steps=None, trans_range_m: float = 0.1):
    """Rotation-only refinement against the colours trusted cameras give the shared LiDAR points (the
    photometric-consistency idea of OmniColor / Sensors 2025, used here only for cameras the edge cost cannot pin
    down). Coarse to fine: the image is blurred with sigma, the step halves. Points: those this camera sees
    (depth buffer, body mask) at its starting pose and that have a reference colour. trans_steps (m, one per
    stage) also frees the translation, bounded by trans_range_m. Returns (camera, points)."""
    import cv2
    from .colorize import unmasked, visible
    uv, vis = visible(cam, pts)
    vis = unmasked(vis, uv, mask)
    idx = np.nonzero(vis & have_ref)[0]
    p, ref = pts[idx], ref_rgb[idx].astype(float)
    x = np.zeros(6)
    if len(idx) < 200:
        return cam, len(idx)
    tsteps = trans_steps if trans_steps is not None else [0.0] * len(steps)
    for sigma, step, tstep in zip(sigmas, steps, tsteps):
        img = image.astype(np.float32)
        if sigma > 0:
            img = cv2.GaussianBlur(img, (0, 0), sigma)
        f = lambda r: photometric_cost(cam.with_extrinsic(perturb(cam.T_lidar_cam, r[:3], r[3:])), p, ref, img,
                                       mask=mask)
        best, improved = f(x), True
        while improved:
            improved = False
            for i in (range(6) if trans_steps is not None else range(3)):
                for s in (-1.0, 1.0):
                    y = x.copy()
                    y[i] += s * (step if i < 3 else tstep)
                    if np.abs(y[:3]).max() > range_deg or np.abs(y[3:]).max() > trans_range_m:
                        continue
                    c = f(y)
                    if c < best - 1e-6:
                        x, best, improved = y, c, True
    return cam.with_extrinsic(perturb(cam.T_lidar_cam, x[:3], x[3:])), len(idx)


def photometric_quality(cam: Camera, pts: np.ndarray, ref_rgb: np.ndarray, have_ref: np.ndarray, image: np.ndarray,
                        mask=None, sigma: float = 3.0, probe_deg: float = 0.5) -> float:
    """Like edge_quality, for the photometric cost: mean cost rise for a probe_deg turn about each axis (both
    signs) over the cost at this pose, with the image blurred by sigma. Near 0: the shared points carry no
    usable texture (sky, uniform soil) and the photometric fit is not evidence."""
    import cv2
    from .colorize import unmasked, visible
    uv, vis = visible(cam, pts)
    idx = np.nonzero(unmasked(vis, uv, mask) & have_ref)[0]
    if len(idx) < 200:
        return 0.0
    img = image.astype(np.float32)
    if sigma > 0:
        img = cv2.GaussianBlur(img, (0, 0), sigma)
    p, ref = pts[idx], ref_rgb[idx].astype(float)
    c0 = photometric_cost(cam, p, ref, img, mask=mask)
    rises = []
    for i in range(3):
        for s in (-1.0, 1.0):
            d = np.zeros(3)
            d[i] = s * probe_deg
            rises.append(photometric_cost(cam.with_extrinsic(perturb(cam.T_lidar_cam, d, [0, 0, 0])), p, ref, img,
                                          mask=mask) - c0)
    return float(np.mean(rises) / max(c0, 1e-6))


def refine_rig(cameras: dict, edge_pts: np.ndarray, pts: np.ndarray, images: dict, masks: dict | None = None,
               quality_min: float = 0.06, anchors: list | None = None, photo_quality_min: float = 0.1,
               position: bool = False):
    """Calibrate a whole camera rig from one scan (R17 calibration tool, automatic step).

    1. Every camera: edge alignment (refine). Use lidar_edges with the self box, so the rover's own body gives
       no silhouettes.
    2. Cameras whose edge minimum is sharp (edge_quality >= quality_min) are anchors and keep the edge result; a
       given anchors list (the user's choice in the calibration tool) replaces this rule.
    3. Every other camera: its edge result is not trusted. It is refined photometrically from its *starting*
       pose against the colours the anchors give the shared points, and the result is kept only if that
       minimum is sharp (photometric_quality >= photo_quality_min); otherwise the camera keeps its starting
       pose and is reported "unobservable" (no evidence in this scene: sky, uniform soil, nothing shared).
       Moving a camera without evidence made it worse (EXP_COLOR_002 attempt 3: an upward camera 2 -> 5 deg).
    Anchoring matters: photometric consistency alone does not fix the absolute rotation, and bad references pull
    good cameras off (leave-one-out against all other cameras failed in EXP_COLOR_002 exploration).
    position=True also corrects the mount translation (module docstring): anchors by a second, six-degree edge
    search from their rotation result (rotation within 1 deg, translation within 6 cm), the others in step 3 in
    six degrees (translation steps 2, 1, 0.5, 0.25 cm, within 10 cm).
    Returns (cameras, report per camera; method "edge" | "photometric" | "unobservable")."""
    from .colorize import colorize
    masks = masks or {}
    out, report = {}, {}
    for n, cam in cameras.items():
        if n not in images:
            continue
        f, c0, c1 = refine(cam, edge_pts, images[n], mask=masks.get(n))
        dist = edge_distance(images[n], mask=masks.get(n))
        q = edge_quality(f, edge_pts, dist, c1, mask=masks.get(n))
        out[n] = f
        report[n] = {"edge_cost_before": round(c0, 2), "edge_cost_after": round(c1, 2), "edge_quality": round(q, 3),
                     "anchor": bool(q >= quality_min) if anchors is None else n in anchors, "method": "edge"}
    if position:
        for n in out:
            if report[n]["anchor"]:
                out[n], _, c2 = refine(out[n], edge_pts, images[n], rot_range_deg=1.0, trans_range_m=0.06, dof="all",
                                       mask=masks.get(n))
                report[n].update(edge_cost_after=round(c2, 2), position=True)
    good = {n: out[n] for n in out if report[n]["anchor"]}
    rgb, src = None, None
    if good:
        rgb, src, _, _ = colorize(pts, good, images, masks=masks)
    for n in out:
        if report[n]["anchor"]:
            continue
        out[n], report[n]["method"] = cameras[n], "unobservable"
        if rgb is None:
            continue
        f, shared = photometric_refine(cameras[n], pts, rgb, src >= 0, images[n], mask=masks.get(n),
                                       trans_steps=(0.02, 0.01, 0.005, 0.0025) if position else None)
        pq = photometric_quality(f, pts, rgb, src >= 0, images[n], mask=masks.get(n), sigma=0.0) if shared >= 200 \
            else 0.0
        report[n].update(shared_points=int(shared), photometric_quality=round(pq, 3))
        if pq >= photo_quality_min:
            out[n], report[n]["method"] = f, "photometric"
    return out, report


def extrinsic_error(T_est: np.ndarray, T_true: np.ndarray):
    """(rotation error deg, translation error m) between two optical->LiDAR transforms."""
    D = np.linalg.inv(T_true) @ T_est
    ang = math.degrees(math.acos(np.clip((np.trace(D[:3, :3]) - 1) / 2, -1.0, 1.0)))
    return ang, float(np.linalg.norm(D[:3, 3]))
