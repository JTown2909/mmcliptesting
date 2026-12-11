"""Replay matcher candidates from the laundry pool entry in the emulator and run the finish.
usage: lpverify.py part nparts   (reads lpmatch_candidates.txt, writes lpverify_<part>.txt)"""
import sys, os, json, re; sys.path.insert(0, ".")
from lpfinal import *
part, nparts = int(sys.argv[1]), int(sys.argv[2])
H8 = dict(U=(0, 80), UL=(-69, 69), L=(-80, 0), DL=(-69, -69), D=(0, -80), DR=(69, -69), R=(80, 0), UR=(69, 69))
g = G(ROM); g.load(LP); g.run([(2, 0, 0, 0)]); base = f"/dev/shm/_lv{os.getpid()}.m64"; g.save(base)
def step(a):
    if a.startswith("Pin "):
        sx, sy = H8[a[4:]]
        g.target_untarget_snap(); g.run([(6, Z, 0, 0), (150, Z, sx, sy), (10, Z, 0, 0), (10, 0, 0, 0)])
    else: do(g, a)
out = open(SP + f"/lpverify_{part}.txt", "a")
seen = set()
lines = [json.loads(l) for l in open(SP + "/lpmatch_candidates.txt")]
for c in lines[part::nparts]:
    key = (tuple(c["actions"]), c["info"])
    if key in seen: continue
    seen.add(key)
    m = re.match(r"(\w+) bin (\w+) e=(\d)", c["info"]); fin, e = m.group(1), int(m.group(3))
    g.load(base)
    for a in c["actions"]: step(a)
    x, y, z, f = g.pos()
    ok = (final_z if fin == "holdz" else final)(g, e)
    msg = f"{'CLIP' if ok else 'fail'} {' | '.join(c['actions'])} | {'hold Z' if fin == 'holdz' else 'tap target'} | Up {4 + e} + A  (rest {x:.4f},{z:.4f} facing {f:04X}; {c['info']})"
    out.write(msg + "\n"); out.flush()
    if ok: print(msg, flush=True)
print("done", flush=True)
