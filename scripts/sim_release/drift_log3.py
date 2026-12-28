#!/usr/bin/env python3
"""1 Hz, simulation only. cols: wall truth_x truth_y err_pub pit_true pit_mapped ramp_w(-5) ramp_w(-7) ramp_w(-9)
pit_true: base_link (truth) to the pit rectangle (map x 2..4, y -7..-5); pit_mapped: published pose to the nearest
lethal /mapping/traversability cell inside the pit window (x 0..6, y -9..-3); ramp_w: width of the non-lethal band
through y=0 at that map x (ramp spans |y|<=1.5)."""
import sys, time, math, collections, numpy as np, rclpy, tf2_ros
from rclpy.node import Node
from nav_msgs.msg import Odometry, OccupancyGrid
from rclpy.qos import QoSProfile, DurabilityPolicy, ReliabilityPolicy
out = open(sys.argv[1], 'a')
rclpy.init(); n = Node('drift_log3')
buf = tf2_ros.Buffer(); tf2_ros.TransformListener(buf, n)
st = lambda s: s.sec + s.nanosec * 1e-9
gt = collections.deque(maxlen=600); grid = [None]
n.create_subscription(Odometry, '/sim/ground_truth/odometry', lambda m: gt.append((st(m.header.stamp), m.pose.pose.position)), 50)
qos = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL, reliability=ReliabilityPolicy.RELIABLE)
n.create_subscription(OccupancyGrid, '/mapping/traversability', lambda m: grid.__setitem__(0, m), qos)
def rect(x, y, x0, x1, y0, y1):
    return math.hypot(max(x0 - x, x - x1, 0.0), max(y0 - y, y - y1, 0.0))
def tick():
    if not gt: return
    try: tr = buf.lookup_transform('map', 'base_link', rclpy.time.Time())
    except Exception: return
    t = st(tr.header.stamp)
    s, g = min(gt, key=lambda h: abs(h[0] - t))
    if abs(s - t) > 0.15: return
    p = tr.transform.translation; tx, ty = -(g.x + 24.0), -(g.y + 4.0)
    pit_true = rect(tx, ty, 2, 4, -7, -5); pit_map = float('nan'); widths = [float('nan')] * 3
    m = grid[0]
    if m is not None:
        w, h, r = m.info.width, m.info.height, m.info.resolution
        ox, oy = m.info.origin.position.x, m.info.origin.position.y
        a = np.array(m.data, dtype=np.int16).reshape(h, w)
        xs = ox + (np.arange(w) + 0.5) * r; ys = oy + (np.arange(h) + 0.5) * r
        X, Y = np.meshgrid(xs, ys)
        win = (X > 0) & (X < 6) & (Y > -9) & (Y < -3) & (a >= 100)
        if win.any(): pit_map = float(np.min(np.hypot(X[win] - p.x, Y[win] - p.y)))
        for k, x0 in enumerate((-5.0, -7.0, -9.0)):
            col = int((x0 - ox) / r); row0 = int((0.0 - oy) / r)
            if 0 <= col < w and 0 <= row0 < h and a[row0, col] < 100 and a[row0, col] >= 0:
                lo = row0; hi = row0
                while lo - 1 >= 0 and 0 <= a[lo - 1, col] < 100: lo -= 1
                while hi + 1 < h and 0 <= a[hi + 1, col] < 100: hi += 1
                widths[k] = (hi - lo + 1) * r
            else:
                widths[k] = 0.0
    out.write(f"{time.time():.1f} {tx:.3f} {ty:.3f} {math.hypot(p.x-tx, p.y-ty):.3f} {pit_true:.3f} {pit_map:.3f} "
              f"{widths[0]:.1f} {widths[1]:.1f} {widths[2]:.1f}\n"); out.flush()
n.create_timer(1.0, tick)
rclpy.spin(n)
