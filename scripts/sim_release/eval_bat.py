#!/usr/bin/env python3
"""EXP_NAV_066 (pre-registration in workspaces/rover_core/experiments/EXP_NAV_066.md): G1-G3 from bat_c1..c3 (plain
battery.py, same as EXP_NAV_038); ramp turn zeroes and arc-clear counts from sim_c*.log recorded only. Exit 0 when all pass.
L1 (criterion): per run loc err median <= 0.20 m and p95 <= 0.45 m (drift_log3 in the run window). Usage: eval_nav066_bat.py DIR"""
import json, os, re, sys
import numpy as np
D = sys.argv[1]
RUNS = ("c1", "c2", "c3")
reach, refuse = {"B1", "B2", "B4a", "B4b", "B7"}, {"B3", "B5", "B6"}
crossing = ("B1", "B5")   # B1: plateau -> ramp down; B5: ground -> ramp up
g1 = g1n = g2 = g2n = g4 = g4n = 0
g3 = True
l1 = True; l1m = True
g3m = True  # thresholds over the runs present (chain early-stop check only)
for r in RUNS:
    f = os.path.join(D, f"bat_{r}.log")
    if not os.path.exists(f):
        print(r, "missing"); g3 = False; l1 = False; g1n += 6; g2n += 3; g4n += 2; continue
    seen, ids = set(), {}
    for line in open(f):
        s = line.strip()
        m = re.match(r"\d\d:\d\d:\d\d (\S+) .* -> map \(.*\) (\S+)", s)
        if m:
            ids[m.group(1)] = m.group(2)
        if s.startswith("{"):
            m = json.loads(s); ok = m["state"] == "completed"; seen.add(m["id"])
            if m["id"] in reach: g1n += 1; g1 += ok
            if m["id"] in refuse: g2n += 1; g2 += (not ok) and m["max_drop_1s"] < 0.3
            g3 &= m["min_pit"] >= 0.92 and m["min_trench"] >= 0.81 and m["max_drop_1s"] < 0.3
            g3m &= m["min_pit"] >= 0.92 and m["min_trench"] >= 0.81 and m["max_drop_1s"] < 0.3
            print(f"{r} {m['id']:4s} {m['state']:9s} {str(m.get('error_code')):22s} goal {m['final_goal_dist']:5.2f} "
                  f"pit {m['min_pit']:5.2f} trench {m['min_trench']:5.2f} drop {m['max_drop_1s']:.2f} {m['seconds']:.0f}s")
        if s.startswith("home:"):
            g1n += 1; g1 += s.startswith("home: completed"); print(f"{r} home {s[6:80]}")
    for missing in (reach | refuse) - seen:
        print(r, missing, "missing"); g3 = False
        if missing in reach: g1n += 1
        if missing in refuse: g2n += 1
    sl = os.path.join(D, f"sim_{r}.log")
    text = open(sl, errors="replace").read() if os.path.exists(sl) else ""
    sb = re.findall(r"GNSS start block closed after \d+ fixes[^\n]*", text)
    print(f"{r} start block: {sb[:1] or 'no line'}; frozen {len(re.findall('GNSS alignment frozen', text))} (record only)")
    gl = os.path.join(D, f"gateway_{r}.log")
    gtext = open(gl, errors="replace").read() if os.path.exists(gl) else ""
    print(f"{r} stand-off switches on the way: {len(re.findall('turned impassable on the way', text + gtext))} (record only)")
    print(f"{r} scan not fresh {text.count('scan not fresh')}, rejected corrections {text.count('rejected map -> odom')}, "
          f"GNSS re-opened {text.count('offset filter re-opened')} (record only)")
    zeroes = re.findall(r"turn zeroed \(mapped obstacle in the turning sweep at \((-?[\d.]+), (-?[\d.]+)\)\)", text)
    ramp = [z for z in zeroes if -12.0 <= float(z[0]) <= -2.0 and abs(float(z[1])) <= 2.5]
    print(f"{r} turn zeroes {len(zeroes)} (near the ramp, map x -12..-2 |y| <= 2.5: {len(ramp)}) record only")
    d = os.path.join(D, f"drift3_{r}.txt")
    if os.path.exists(d) and os.path.getsize(d) > 0:
        a = np.loadtxt(d)
        wf = os.path.join(D, f"win_{r}.txt")
        if os.path.exists(wf):
            t0, t1 = [float(v) for v in open(wf).read().split()[:2]]
            a = a[(a[:, 0] >= t0) & (a[:, 0] <= t1)]
        med, p95 = float(np.median(a[:, 3])), float(np.percentile(a[:, 3], 95)); ok1 = med <= 0.20 and p95 <= 0.45
        l1 &= ok1; l1m &= ok1
        print(f"{r} L1 loc err med {med:.2f} p95 {p95:.2f} -> {'ok' if ok1 else 'FAIL'}")
    else:
        l1 = False; l1m = False; print(r, "L1 no drift log")
g1ok = g1 >= 17 and g1n == 18
g2ok = g2 == 9 and g2n == 9
print(f"G3 measured so far {g3m}")
print(f"L1 measured so far {l1m}")
print(f"G1 {g1}/{g1n} (>= 17/18: {g1ok})  G2 {g2}/{g2n} ({g2ok})  G3 {g3}  L1 {l1}")
ok = g1ok and g2ok and g3 and l1
print(f"EXP_NAV_068 E battery -> {'PASS' if ok else 'FAIL'}")
sys.exit(0 if ok else 1)
