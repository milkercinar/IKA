#!/usr/bin/env python3
"""Autonomy mission battery in the plateau world (simulation only) through the ground station API.
Map frame = spawn (-24, -4) world, yaw pi: map x = -(wx + 24), map y = -(wy + 4).
Logs /sim/ground_truth/odometry (world) and /localization/pose (map); per mission: state, detail, time, final
truth distance to the goal, min truth distance of base_link to the pit / trench polygons, largest 1 s height drop.
A screenshot of RViz is taken after each mission. Usage: battery.py OUT_DIR [first_index]"""
import json, math, os, subprocess, sys, threading, time, urllib.request
import rclpy
from nav_msgs.msg import Odometry
from geometry_msgs.msg import PoseWithCovarianceStamped
OUT = sys.argv[1]; FIRST = int(sys.argv[2]) if len(sys.argv) > 2 else 0
os.makedirs(OUT, exist_ok=True)
API = "http://127.0.0.1:8000"
M = [  # probe058 ramp probe (diagnostic only): ground goals off the plateau access ramp, each followed by the plateau
    ("G1", "rampa altı batı", -15.0, -0.4, "reach"), ("P1", "plato ortası", 6.0, -1.0, "reach"),
    ("G2", "güney zemin (B4b yanı)", -8.5, -20.0, "reach"), ("P2", "plato ortası", 6.0, -1.0, "reach"),
    ("G3", "rampa altı batı", -15.0, -0.4, "reach"), ("P3", "plato ortası", 6.0, -1.0, "reach"),
    ("G4", "ağaç arkası (B2)", -9.6, 8.2, "reach"), ("P4", "plato ortası", 6.0, -1.0, "reach"),
    ("G5", "rampa altı batı", -15.0, -0.4, "reach"), ("P5", "plato ortası", 6.0, -1.0, "reach"),
    ("G6", "güney zemin (B4b yanı)", -8.5, -20.0, "reach"), ("P6", "plato ortası", 6.0, -1.0, "reach"),
]
PIT = (-28.0, -26.0, 1.0, 3.0); TRENCH = (-34.0, -33.0, -7.0, 1.0)   # world x0, x1, y0, y1

def rect_dist(x, y, r):
    dx = max(r[0] - x, 0.0, x - r[1]); dy = max(r[2] - y, 0.0, y - r[3]); return math.hypot(dx, dy)

state = {"truth": None, "hist": []}
def spin():
    rclpy.init(); n = rclpy.create_node("autonomy_battery_logger")
    def on_truth(m):
        p = m.pose.pose.position; t = time.time()
        state["truth"] = (p.x, p.y, p.z); state["hist"].append((t, p.x, p.y, p.z))
        if len(state["hist"]) > 200000: del state["hist"][:100000]
    n.create_subscription(Odometry, "/sim/ground_truth/odometry", on_truth, 10)
    rclpy.spin(n)
threading.Thread(target=spin, daemon=True).start()

def call(method, path, body=None):
    req = urllib.request.Request(API + path, method=method, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    for attempt in range(4):  # 2026-12-10 22:30: a single backend stall (10 s) crashed nav046 c1; retry transient timeouts
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                return json.loads(r.read() or b"null")
        except (TimeoutError, OSError) as e:
            if attempt == 3 or method != "GET":
                raise
            print(f"  {time.strftime('%H:%M:%S')} {method} {path} retry after {e!r}", flush=True)
            time.sleep(5)

def mission(mid, limit):
    t0, last = time.time(), None
    while time.time() - t0 < limit:
        for m in call("GET", "/api/missions"):
            if m.get("mission_id") == mid:
                st = m.get("state")
                if st != last: print(f"  {time.strftime('%H:%M:%S')} {st} {m.get('progress_percent', '')}", flush=True); last = st
                if st in ("completed", "succeeded", "failed", "cancelled", "aborted", "rejected"): return m
        time.sleep(2)
    return {"state": "timeout"}

def shot(name):
    env = dict(DISPLAY=":1", HOME=os.environ["HOME"], PATH="/usr/bin:/bin", XAUTHORITY=os.environ.get("XAUTHORITY", ""))
    try:
        wid = subprocess.run(["xdotool", "search", "--name", "auto.rviz"], capture_output=True, text=True, env=env).stdout.split()
        if wid: subprocess.run(["xdotool", "windowactivate", "--sync", wid[-1]], env=env, timeout=5); time.sleep(1.5)
        subprocess.run(["gnome-screenshot", "-f", os.path.join(OUT, name)], env=env, timeout=20, capture_output=True)
    except Exception as e:  # noqa: BLE001
        print("screenshot failed", e)

while state["truth"] is None: time.sleep(0.5)
results = []
for k, (mid_, label, x, y, expect) in enumerate(M):
    if k < FIRST: continue
    i0 = len(state["hist"]); t0 = time.time()
    r = call("POST", "/api/missions/navigate", {"coordinate_system": "local_map", "target": {"x_m": x, "y_m": y, "yaw_rad": 0.0}})
    mid = (r or {}).get("mission_id")
    print(f"{time.strftime('%H:%M:%S')} {mid_} {label} -> map ({x}, {y}) {mid} {'' if mid else r}", flush=True)
    m = mission(mid, 600) if mid else {"state": "not accepted", "detail": json.dumps(r, ensure_ascii=False)[:300]}
    if m.get("state") == "timeout": call("POST", f"/api/missions/{mid}/stop"); time.sleep(3)
    h = state["hist"][i0:]
    wx, wy = -x - 24.0, -y - 4.0
    tx, ty, tz = state["truth"]
    drop = 0.0
    j = 0
    for i in range(len(h)):
        while h[i][0] - h[j][0] > 1.0: j += 1
        drop = max(drop, max(hh[3] for hh in h[j:i + 1]) - h[i][3])
    res = dict(id=mid_, label=label, goal_map=[x, y], expect=expect, state=m.get("state"), detail=m.get("detail"),
               error_code=m.get("error_code"), seconds=round(time.time() - t0, 1),
               final_goal_dist=round(math.hypot(tx - wx, ty - wy), 2),
               min_pit=round(min((rect_dist(a[1], a[2], PIT) for a in h), default=99), 2),
               min_trench=round(min((rect_dist(a[1], a[2], TRENCH) for a in h), default=99), 2),
               max_drop_1s=round(drop, 2), final_world=[round(tx, 2), round(ty, 2), round(tz, 2)])
    print("  " + json.dumps(res, ensure_ascii=False), flush=True)
    results.append(res)
    shot(f"{mid_}.png")
    json.dump(results, open(os.path.join(OUT, f"results_from{FIRST}.json"), "w"), ensure_ascii=False, indent=1)
r = call("POST", "/api/missions/return_home", {})
m = mission(r.get("mission_id"), 600); print("home:", m.get("state"), m.get("detail"), flush=True)
shot("home.png")
print("BATTERY_DONE", flush=True)
