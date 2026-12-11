"""Laundry pool: prefix | run d1 n1 | [run d2 n2] | shield | ONE cheap turn | finish.
The turn replaces 'align to 4000 + spin x2 + ESS to 0400'. ESS / spin-in-place results are exact
arithmetic, so every option is screened against the clip line before anything is emulated.
usage: lpsearch2.py part nparts prefixes"""
import sys, os, math; sys.path.insert(0, ".")
from lpfinal import *
part, nparts = int(sys.argv[1]), int(sys.argv[2])
PREFIXES = sys.argv[3].split(",")
N1 = N2 = 30
NOTCH = dict(U=(0, 80), UL=(-69, 69), L=(-80, 0), DL=(-69, -69), D=(0, -80), DR=(69, -69), R=(80, 0), UR=(69, 69))
# clip rest point for facing f, walk 4+e frames (measured with lpfinal / strips.py, e=0; e shifts ~9 units back)
def strip(f, e):
    t = (f - 0x0240)
    x = -1434.913 - t * (2.635 / 0x200); z = 380.594 + t * (0.258 / 0x200)
    a = (f + 0xD7) / 65536 * 2 * math.pi
    return x - 9 * e * math.sin(a), z - 9 * e * math.cos(a)
def turn_options(f0):
    """exact one-step turns from facing f0: ESS L/R k, spins in place n (each counted as one step group)"""
    out = [("", f0)]
    for k in range(1, 9):
        out.append((f"ESS Lx{k}", (f0 + 0x708 * k) & 0xFFFF)); out.append((f"ESS Rx{k}", (f0 - 0x708 * k) & 0xFFFF))
    for n in range(1, 5): out.append((f"SpinInPlace x{n}", (f0 - 0x1E0 * n) & 0xFFFF))
    return out
BOXX, BOXZ = (-1442.0, -1432.0), (355.0, 392.0)
import json, glob, numpy as np
WIN = {}
for fn in glob.glob(SP + "/lpwindows_*.jsonl"):
    for l in open(fn):
        r = json.loads(l)
        if r["rows"]: WIN[(r.get("finish", "tap"), r["bin"] >> 4, r["e"])] = np.array(r["rows"])
def in_window(fin, f, e, x, z, tol=0.01):
    rows = WIN.get((fin, f >> 4, e))
    if rows is None: return False
    if not (rows[0, 0] - 0.03 <= z <= rows[-1, 0] + 0.03): return False
    return np.interp(z, rows[:, 0], rows[:, 1]) - tol <= x <= np.interp(z, rows[:, 0], rows[:, 2]) + tol
g = G(ROM); g.load(LP); g.run([(2, 0, 0, 0)])
pid = os.getpid(); base = f"/dev/shm/_l2b{pid}.m64"; g.save(base); tmp = f"/dev/shm/_l2_{pid}"
out = open(SP + f"/lpsearch2_{part}.txt", "a")
ncand = [0]
def near(x, z, m): return BOXX[0] - m < x < BOXX[1] + m and BOXZ[0] - m < z < BOXZ[1] + m
def do_prefix(p):
    g.load(base)
    for a in [s.strip() for s in p.split("+") if s.strip()]:
        if a == "T": g.run([(8, Z, 0, 0)])
        elif a.startswith("Snap"):   # ESS snap: hold the ESS tilt toward a camera direction until Link stops turning
            sx, sy = dict(SnapR=(20, 0), SnapL=(-20, 0), SnapD=(0, -20))[a]
            g.run([(30, 0, sx, sy), (2, 0, 0, 0)])
        else: do(g, a)
def check_after_shield(label):
    g.save(tmp + "_sh.m64")
    x, y, z, f0 = g.pos()
    # tap-turn variants need emulation of the tap; plain ESS/spin variants are arithmetic
    bases = [("", f0, None)]
    for t in ("U", "L", "D", "R", "UL", "UR", "DL", "DR"):   # full diagonals allowed for shield turns
        g.load(tmp + "_sh.m64"); do(g, f"Tap {t}"); _, _, _, ft = g.pos(); bases.append((f"Tap {t}", ft, t))
    for tname, fb, tap in bases:
        for oname, f in turn_options(fb):
            if not (0x0230 <= f <= 0x0450): continue
            if tap and oname: pass          # tap + ESS/spin = 2 steps, still allowed
            for fin, e in [(fi, e) for fi in ("tap", "holdz") for e in (0, 1, 2)] if WIN else [("tap", e) for e in (0, 1, 2)]:
                if WIN: hit = in_window(fin, f, e, x, z)
                else: sx, sz = strip(f, e); hit = abs(x - sx) < 0.3 and abs(z - sz) < 1.5
                if hit:
                    ncand[0] += 1
                    g.load(tmp + "_sh.m64")
                    if tap: do(g, f"Tap {tap}")
                    if oname: do(g, oname)
                    if (final_z if fin == "holdz" else final)(g, e):
                        turn = " + ".join(s for s in (tname, oname) if s) or "no turn"
                        msg = f"CLIP {label} | shield | {turn} | {'hold Z' if fin == 'holdz' else 'tap target'} | Up {4 + e} + A  (rest {x:.4f},{z:.4f} facing {f:04X})"
                        print(msg, flush=True); out.write(msg + "\n"); out.flush()
tasks = [(p, d1) for p in PREFIXES for d1 in NOTCH]
for p, d1 in tasks[part::nparts]:
    do_prefix(p); g.save(tmp + "_p.m64")
    s1, t1 = NOTCH[d1]
    for n1 in range(1, N1 + 1):
        g.load(tmp + "_p.m64"); g.run([(n1, 0, s1, t1)]); g.save(tmp + "_r1.m64")
        x, _, z, _ = g.pos()
        if near(x, z, 16):
            g.run([(10, R, 0, 0)]); x2, _, z2, _ = g.pos()
            if near(x2, z2, 0): check_after_shield(f"{p or '-'} | run {d1} {n1}")
        for d2 in NOTCH:
            if d2 == d1: continue
            s2, t2 = NOTCH[d2]
            g.load(tmp + "_r1.m64")
            for n2 in range(1, N2 + 1):
                g.frame(0, s2, t2)
                x, _, z, _ = g.pos()
                if near(x, z, 16):
                    g.save(tmp + "_r2.m64")
                    g.run([(10, R, 0, 0)]); x2, _, z2, _ = g.pos()
                    if near(x2, z2, 0): check_after_shield(f"{p or '-'} | run {d1} {n1} | run {d2} {n2}")
                    g.load(tmp + "_r2.m64")
    print(f"done {p!r} {d1} candidates so far {ncand[0]}", flush=True)
