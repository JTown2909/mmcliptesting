"""Displacement of each move for every facing bin, measured so that the move ENDS near the clip spot:
pass 1 starts at the target, pass 2 starts at target - D1 (where it really has to start).
Output lpdisp_<part>.jsonl: {a, move, dx, dz, fa (facing after), sx, sz (pass-2 start)}"""
import sys, os, json; sys.path.insert(0, ".")
from lpfinal import *
part, nparts = int(sys.argv[1]), int(sys.argv[2])
MOVES = ["SidehopL", "SidehopR", "ScootFwd", "Backflip", "ZSpinU", "ZSpinL", "ZSpinR", "ScootL1", "ScootR1"]
TX, TZ = -1437.20, 380.70           # centre of the clip slivers
g = G(ROM); g.load(LP); g.run([(2, 0, 0, 0)]); g.save("/dev/shm/_lpf0.m64")
done = set()
fn = SP + f"/lpdisp_{part}.jsonl"
if os.path.exists(fn):
    for l in open(fn): r = json.loads(l); done.add((r["a"], r["move"]))
out = open(fn, "a")
def run(x, z, a, m):
    place(g, x, z, a); x0, _, z0, _ = g.pos(); do(g, m); x1, _, z1, f1 = g.pos()
    return x1 - x0, z1 - z0, f1, x0, z0
for b in range(part, 4096, nparts):
    a = b * 16 + 8
    for m in MOVES:
        if (a, m) in done: continue
        d1x, d1z, _, _, _ = run(TX, TZ, a, m)
        dx, dz, fa, sx, sz = run(TX - d1x, TZ - d1z, a, m)
        ok = abs(sx - (TX - d1x)) < 1.0 and abs(sz - (TZ - d1z)) < 1.0    # start must be standable floor
        out.write(json.dumps(dict(a=a, move=m, dx=dx, dz=dz, fa=fa, sx=sx, sz=sz, ok=ok)) + "\n")
    out.flush()
