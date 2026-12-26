"""lpfix: every route lp6/lp7/lp8 logged as POS puts Link exactly in a clip sliver, but with the wrong facing.
Turns in place (snaps, ESS, spins, first person) don't move Link, so for each distinct spot take its shortest
route and BFS over in-place turn steps keyed by (facing, camera) until the facing lands in the 16-unit bin that
spot's sliver needs; then run the real finish. FP resets the camera to right behind Link, so FP + snap nudges
the facing by a few units - the fine adjustment the ESS/spin grid can't make.
usage: lpfix.py part nparts maxturns"""
import sys, os, re, glob
sys.path.insert(0, ".")
from lpsteps import *
part, nparts, MAXT = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
TURNS = ["FP", "SnapU", "SnapD", "SnapL", "SnapR"] + [f"ESS {s}x{k}" for s in "LR" for k in range(1, 9)] \
      + [f"SpinInPlace x{n}" for n in range(1, 5)]
def kind(a): return "ESS" if a.startswith("ESS") else a.split()[0] if a.startswith("Spin") else a
def allowed(prev, a):
    if prev is None: return True
    if prev.startswith("Snap") and a.startswith("Snap"): return False
    return kind(prev) != kind(a) or prev.startswith("Snap")

# distinct spots -> shortest logged route
best = {}
for fn in glob.glob("data/lp*/lp*.log") + glob.glob(SP + "/lp8_*.out"):
    for l in open(fn):
        m = re.match(r"POS steps=(\d+) (.*?)  \(rest (-?[\d.]+),(-?[\d.]+) facing ([0-9A-F]+)", l)
        if not m: continue
        path = m[2].split(" | "); key = (round(float(m[3]), 3), round(float(m[4]), 3))
        if key not in best or len(path) < len(best[key]): best[key] = path
spots = sorted(best.items())[part::nparts]
print(f"part {part}: {len(spots)} spots", flush=True)

g = G(ROM)
out = open(SP + f"/lpfix_{part}.txt", "a")
def need_bins(x, z):
    return {b for (fin, b, e), rows in W.items() if sliver_dist(rows, x, z) <= 0.02}
def replay(path):
    g.load(LP); g.run([(2, 0, 0, 0)])
    for a in path:
        if step(g, a) is False: return False
    return True
for (sx, sz), route in spots:
    if not replay(route): print("route failed", route, flush=True); continue
    x0, y0, z0, f0 = g.pos(); need = need_bins(x0, z0)
    print(f"spot {x0:.4f},{z0:.4f} f {f0:04X} cam {g.cam():04X} needs {[f'{b << 4:04X}' for b in sorted(need)]} via {' | '.join(route)}", flush=True)
    if not need: continue
    seen = {(f0, g.cam()): 0}; found = [False]
    def dfs(tp, d):
        g.save(f"/dev/shm/_fix{part}_{d}.m64")
        if d >= MAXT: return
        for a in TURNS:
            if not allowed(tp[-1] if tp else route[-1], a): continue
            g.load(f"/dev/shm/_fix{part}_{d}.m64")
            if step(g, a) is False: continue
            x, y, z, f = g.pos()
            if abs(x - x0) > 0.001 or abs(z - z0) > 0.001: continue   # a "turn" that moved Link
            k = (f, g.cam())
            if seen.get(k, 99) <= d + 1: continue
            seen[k] = d + 1
            if (f >> 4) in need:
                res = []
                for fin, e, rows in WB.get(f >> 4, ()):
                    if sliver_dist(rows, x, z) <= 0.02:
                        g.save(f"/dev/shm/_fix{part}_f.m64"); okf = (final_z if fin == "holdz" else final)(g, e)
                        g.load(f"/dev/shm/_fix{part}_f.m64")
                        res.append(f"{'hold Z' if fin == 'holdz' else 'tap target'} Up {4 + e}: {'CLIP' if okf else 'no'}")
                msg = f"{'CLIP' if any('CLIP' in r for r in res) else 'FACING'} {' | '.join(route + tp + [a])}  (f {f:04X}) -> {', '.join(res)}"
                print(msg, flush=True); out.write(msg + "\n"); out.flush()
                if "CLIP" in msg: found[0] = True
            dfs(tp + [a], d + 1)
    dfs([], 0)
    print(f"  states {len(seen)}", flush=True)
print("finished", flush=True)
