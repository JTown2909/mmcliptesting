"""Emulated beam search toward the clip slivers. Seeds: jsonl of {path,x,z,f}.
Each level: every beam state x (turn before: none / ESS L,R 1..8 / spin 1..4 / tap 8 dirs) x move; keep the BEAM closest.
Any state within 0.02 of a reachable sliver gets the real finish emulated.
usage: lpbeam.py tag part nparts seeds.jsonl depth beam"""
import sys, os, json; sys.path.insert(0, ".")
from lpsteps import *
tag, part, nparts, seedfn, DEPTH, BEAM = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5]), int(sys.argv[6])
PRE = [""] + [f"ESS {s}x{k}" for s in "LR" for k in range(1, 9)] + [f"SpinInPlace x{n}" for n in range(1, 5)] + [f"Tap {d}" for d in H8]
MOVES = ["ScootFwd", "ScootL1", "ScootR1", "SidehopL", "SidehopR", "Backflip", "ZSpinU", "ZSpinL", "ZSpinR"]
g = G(ROM); g.load(LP); g.run([(2, 0, 0, 0)]); pid = os.getpid(); base = f"/dev/shm/_b{pid}_0.m64"; g.save(base)
ps, cs = f"/dev/shm/_b{pid}_p.m64", f"/dev/shm/_b{pid}_c.m64"
out = open(SP + f"/lpbeam_{tag}_{part}.txt", "a"); log = open(SP + f"/lpbeam_{tag}_{part}.log", "a")
tried = set(); hits = [0]
def check(path, x, z, f, sc):
    """sc = (dist, turn, fin, e): emulate the finish if close enough"""
    if sc[0] > 0.02: return
    key = (round(x, 4), round(z, 4), f, sc[1], sc[2], sc[3])
    if key in tried: return
    tried.add(key); g.save(cs)
    if sc[1]: do(g, sc[1])
    ok = (final_z if sc[2] == "holdz" else final)(g, sc[3])
    msg = f"{'CLIP' if ok else 'fail'} {' | '.join(path + ([sc[1]] if sc[1] else []))} | {'hold Z' if sc[2] == 'holdz' else 'tap target'} | Up {4 + sc[3]} + A  (rest {x:.4f},{z:.4f} facing {f:04X} dist {sc[0]:.4f})"
    out.write(msg + "\n"); out.flush()
    if ok: hits[0] += 1; print(msg, flush=True)
    g.load(cs)
def replay(path):
    g.load(base)
    for a in path: step(g, a)
seeds = [json.loads(l) for l in open(seedfn)]
for s in seeds: s["sc"] = score(s["x"], s["z"], s["f"])
seeds.sort(key=lambda s: s["sc"][0])
beam = seeds[part::nparts][:BEAM]
for s in beam:
    replay(s["path"]); check(s["path"], s["x"], s["z"], s["f"], s["sc"])
seen = {(round(s["x"], 3), round(s["z"], 3), s["f"]) for s in beam}
for lvl in range(1, DEPTH + 1):
    kids = []
    for s in beam:
        replay(s["path"]); g.save(ps)
        for t in PRE:
            if s["path"] and t.startswith("Tap") and s["path"][-1].startswith("Tap"): continue
            g.load(ps)
            if t: do(g, t)
            g.save(cs + ".t")
            for m in MOVES:
                g.load(cs + ".t"); do(g, m)
                x, y, z, f = g.pos()
                k = (round(x, 3), round(z, 3), f)
                if k in seen: continue
                seen.add(k)
                path = s["path"] + ([t] if t else []) + [m]
                sc = score(x, z, f); check(path, x, z, f, sc)
                kids.append(dict(path=path, x=x, z=z, f=f, sc=sc))
    kids.sort(key=lambda s: s["sc"][0])
    beam = kids[:BEAM]
    log.write(f"level {lvl}: {len(kids)} kids, best {[round(k['sc'][0], 4) for k in beam[:5]]} hits {hits[0]}\n"); log.flush()
    print(f"level {lvl} best {beam[0]['sc'][0]:.4f} {beam[0]['path']} hits {hits[0]}", flush=True)
print("done hits", hits[0], flush=True)
