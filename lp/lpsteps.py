"""Shared laundry-pool step execution + clip-window distance scoring (all moves emulated)."""
import sys, json, glob, math; sys.path.insert(0, ".")
import numpy as np
from lpfinal import *
H8 = dict(U=(0, 80), UL=(-69, 69), L=(-80, 0), DL=(-69, -69), D=(0, -80), DR=(69, -69), R=(80, 0), UR=(69, 69))
def step(g, a):
    if a.startswith("Pin "):
        sx, sy = H8[a[4:]]
        g.target_untarget_snap(); g.run([(6, Z, 0, 0), (150, Z, sx, sy), (10, Z, 0, 0), (10, 0, 0, 0)])
    elif a.startswith("Snap"):     # ESS snap: hold the ESS tilt until Link stops turning
        sx, sy = dict(SnapR=(20, 0), SnapL=(-20, 0), SnapD=(0, -20), SnapU=(0, 20))[a]
        g.run([(30, 0, sx, sy), (2, 0, 0, 0)])
    elif a == "T": g.run([(8, Z, 0, 0)])
    elif a.startswith("Run "):     # one timed hold of a full direction: "Run UL 12"
        _, d, n = a.split(); sx, sy = H8[d]; g.run([(int(n), 0, sx, sy)])
    elif a == "Shield": g.run([(10, R, 0, 0), (4, 0, 0, 0)])
    elif a == "Stop": g.run([(25, 0, 0, 0)])
    elif a == "FP": return fp(g)
    else: do(g, a)
FPFLAG = 0x00100000   # Link stateFlags1: first-person view
def fp(g):
    """C-up into first person, C-up back out: the camera ends up right behind Link (from the observatory work).
    Waits on the state flag instead of fixed timings (a C-up right after a turn can be ignored for a few frames)."""
    for _ in range(3):
        g.run([(1, U_CBUTTON, 0, 0)])
        for _ in range(30):
            g.run([(1, 0, 0, 0)])
            if g.u32(LINK + 0xA6C) & FPFLAG: break
        if g.u32(LINK + 0xA6C) & FPFLAG: break
    else: return False
    g.run([(10, 0, 0, 0)])
    for _ in range(3):
        g.run([(1, U_CBUTTON, 0, 0)])
        for _ in range(30):
            g.run([(1, 0, 0, 0)])
            if not g.u32(LINK + 0xA6C) & FPFLAG: break
        if not g.u32(LINK + 0xA6C) & FPFLAG: break
    else: return False
    last, same = g.cam(), 0                    # let the camera settle behind Link
    for _ in range(120):
        g.run([(1, 0, 0, 0)]); c = g.cam(); same = same + 1 if c == last else 0; last = c
        if same >= 10: break
    return True
W = {}
for fn in glob.glob(SP + "/lpwindows_*.jsonl"):
    for l in open(fn):
        r = json.loads(l)
        if r["rows"]: W[(r.get("finish", "tap"), r["bin"] >> 4, r["e"])] = np.array(r["rows"])
WB = {}
for (fin, b, e), rows in W.items(): WB.setdefault(b, []).append((fin, e, rows))
FINAL_TURNS = [("", 0)] + [(f"ESS Lx{k}", 0x708 * k) for k in range(1, 9)] + [(f"ESS Rx{k}", -0x708 * k) for k in range(1, 9)] \
    + [(f"SpinInPlace x{n}", -0x1E0 * n) for n in range(1, 5)] \
    + [(f"SpinInPlace x{n} + ESS {s}x{k}", -0x1E0 * n + (0x708 if s == "L" else -0x708) * k) for n in range(1, 5) for s in "LR" for k in range(1, 9)]
def sliver_dist(rows, x, z):
    zs = rows[:, 0]; zc = min(max(z, zs[0]), zs[-1])
    xl = np.interp(zc, zs, rows[:, 1]); xr = np.interp(zc, zs, rows[:, 2])
    dx = xl - x if x < xl else (x - xr if x > xr else 0.0)
    return math.hypot(dx, z - zc)
def score(x, z, f):
    """min distance to a clip sliver reachable with one final turn; returns (dist, turn, fin, e)"""
    best = (1e9, None, None, None)
    if not (-1500 < x < -1380 and 300 < z < 460): return best
    for name, d in FINAL_TURNS:
        for fin, e, rows in WB.get(((f + d) & 0xFFFF) >> 4, ()):
            dd = sliver_dist(rows, x, z)
            if dd < best[0]: best = (dd, name, fin, e)
    return best

import re as _re
def ess_taps(path):
    """number of steps that need a specific (non-snap) ESS turn; the tap count within a step doesn't matter"""
    return sum(len(_re.findall(r"ESS [LR]x\d+", p)) for p in path)
ALLW = list(W.items())
def pos_dist(x, z):
    """distance to the nearest sliver of any facing bin"""
    if not (-1500 < x < -1380 and 300 < z < 460): return 1e9
    return min(sliver_dist(rows, x, z) for _, rows in ALLW)
