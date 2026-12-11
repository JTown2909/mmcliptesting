"""Emulated beam search v2: ESS snaps (cheap) as turns, budget on counted ESS taps, beam ranked by
position distance to any sliver; near states try snap/turn combos for the facing, then the real finish.
usage: lpbeam2.py tag part nparts seeds.jsonl depth beam essmax"""
import sys, os, json; sys.path.insert(0, ".")
from lpsteps import *
tag, part, nparts, seedfn, DEPTH, BEAM, ESSMAX = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7])
SNAPS = ["SnapU", "SnapD", "SnapL", "SnapR"]
PRE = [""] + SNAPS + [f"ESS {s}x{k}" for s in "LR" for k in range(1, 9)] + [f"SpinInPlace x{n}" for n in range(1, 5)] + [f"Tap {d}" for d in H8]
MOVES = ["ScootFwd", "ScootL1", "ScootR1", "SidehopL", "SidehopR", "Backflip", "ZSpinU", "ZSpinL", "ZSpinR"]
g = G(ROM); g.load(LP); g.run([(2, 0, 0, 0)]); pid = os.getpid(); base = f"/dev/shm/_c{pid}_0.m64"; g.save(base)
ps, cs, ts = f"/dev/shm/_c{pid}_p.m64", f"/dev/shm/_c{pid}_c.m64", f"/dev/shm/_c{pid}_t.m64"
out = open(SP + f"/lpbeam2_{tag}_{part}.txt", "a"); log = open(SP + f"/lpbeam2_{tag}_{part}.log", "a")
tried = set(); hits = [0]
def check(path):
    """Link is near a sliver: try [snap] + arithmetic final turn so the facing lands in a window, emulate the finish."""
    g.save(cs)
    for sn in [""] + SNAPS + [f"Tap {d}" for d in H8] + [f"{a} + Tap {d}" for a in SNAPS for d in H8]:
        g.load(cs)
        for part_ in [p.strip() for p in sn.split(" + ") if p.strip()]: step(g, part_)
        x, y, z, f = g.pos(); g.save(ts)
        for name, d in FINAL_TURNS:
            if ess_taps(path + [name]) > ESSMAX: continue
            for fin, e, rows in WB.get(((f + d) & 0xFFFF) >> 4, ()):
                if sliver_dist(rows, x, z) > 0.02: continue
                key = (round(x, 4), round(z, 4), (f + d) & 0xFFFF, fin, e, g.cam())
                if key in tried: continue
                tried.add(key); g.load(ts)
                if name: do(g, name)
                ok = (final_z if fin == "holdz" else final)(g, e)
                full = path + [t for t in (sn, name) if t]
                msg = f"{'CLIP' if ok else 'fail'} ess={ess_taps(full)} steps={len(full)} {' | '.join(full)} | {'hold Z' if fin == 'holdz' else 'tap target'} | Up {4 + e} + A  (rest {x:.4f},{z:.4f})"
                out.write(msg + "\n"); out.flush()
                if ok: hits[0] += 1; print(msg, flush=True)
    g.load(cs)
def replay(path):
    g.load(base)
    for a in path: step(g, a)
seeds = [json.loads(l) for l in open(seedfn)]
seeds = [s for s in seeds if ess_taps(s["path"]) <= ESSMAX]
for s in seeds: s["d"] = pos_dist(s["x"], s["z"])
seeds.sort(key=lambda s: s["d"])
beam = seeds[part::nparts][:BEAM]
for s in beam:
    if s["d"] < 0.03: replay(s["path"]); check(s["path"])
seen = {(round(s["x"], 3), round(s["z"], 3), s["f"]) for s in beam}
for lvl in range(1, DEPTH + 1):
    kids = []
    for s in beam:
        replay(s["path"]); g.save(ps)
        for t in PRE:
            if ess_taps(s["path"] + [t]) > ESSMAX: continue
            if s["path"] and t.startswith("Tap") and s["path"][-1].startswith("Tap"): continue
            g.load(ps)
            if t: step(g, t)
            g.save(ps + ".t")
            for m in MOVES:
                g.load(ps + ".t"); do(g, m)
                x, y, z, f = g.pos()
                k = (round(x, 3), round(z, 3), f)
                if k in seen: continue
                seen.add(k)
                path = s["path"] + ([t] if t else []) + [m]
                dd = pos_dist(x, z)
                if dd < 0.03: check(path)
                kids.append(dict(path=path, x=x, z=z, f=f, d=dd))
    kids.sort(key=lambda s: (s["d"], ess_taps(s["path"])))
    beam = kids[:BEAM]
    log.write(f"level {lvl}: {len(kids)} kids, best {[round(k['d'], 4) for k in beam[:5]]} hits {hits[0]}\n"); log.flush()
    print(f"level {lvl} best {beam[0]['d']:.4f} {beam[0]['path']} hits {hits[0]}", flush=True)
print("done hits", hits[0], flush=True)
