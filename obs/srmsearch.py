"""Search walk + ESS-angle setups for the woods SRM grotto warp. usage: srmsearch.py part nparts [target]"""
import sys, os, struct; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from srmenv import *
part, nparts = int(sys.argv[1]), int(sys.argv[2]); TARGET = 0x0200
START = int(sys.argv[3]) if len(sys.argv) > 3 else 0     # resume: skip walks with a lower index
STEP = 0x708; DIRS = dict(U=(0, 80), D=(0, -80), L=(-80, 0), R=(80, 0))
def set_yaw(g, v):
    for off in (0x32, 0xBE, 0xAD4): g.write(LINK + off, struct.pack(">H", v & 0xFFFF))
def yaws(g):
    y0, c = g.pos()[3], cam(g); out = {}
    for k in range(-18, 19): out.setdefault((y0 + k * STEP) & 0xFFFF, f"ESS {k:+d}")
    for j, n in enumerate("UL D R".split() if False else ["U", "L", "D", "R"]):
        t = (c + j * 0x4000) & 0xFFFF
        for k in range(-18, 19): out.setdefault((t + k * STEP) & 0xFFFF, f"snap {n} ({t:04X}) ESS {k:+d}")
    return out
walks = [[]] + [[(d, n)] for d in "UDLR" for n in list(range(1, 31)) + [90]]
walks += [[(d1, n1), (d2, n2)] for d1 in "UDLR" for n1 in (5, 10, 20, 90) for d2 in "UDLR" if d2 != d1 for n2 in (3, 6, 10, 15, 25, 90)]
if os.environ.get("WALKSET") == "2":     # every two-segment walk of 1-30 frames each, shuffled (skipping set 1)
    import random
    done = set(map(str, walks))
    walks = [[(d1, n1), (d2, n2)] for d1 in "UDLR" for n1 in range(1, 31) for d2 in "UDLR" if d2 != d1 for n2 in range(1, 31)]
    walks = [w for w in walks if str(w) not in done]; random.Random(7).shuffle(walks)
g = Game(ROM); g.step(5); g.load(ST); g.step(1); pid = os.getpid(); S0, S1 = f"/dev/shm/_w{pid}a.m64", f"/dev/shm/_w{pid}b.m64"; g.save(S0)
out = open(SP + f"/srmsearch{os.environ.get('SRMTAG', '')}{os.environ.get('WALKSET', '')}_{part}.txt", "a"); n_eval = 0
for wi, w in enumerate(walks):
    if wi % nparts != part or wi < START: continue
    open(SP + f"/srmsearch{os.environ.get('SRMTAG', '')}{os.environ.get('WALKSET', '')}_{part}.cur", "w").write(str(wi))
    g.load(S0)
    for d, n in w: g.frame(0, *DIRS[d], n); g.frame(0, 0, 0, 20)
    if g.u32(LINK + 0x34C) == 0: continue                      # dropped the stale actor somehow
    x, y, z, a0 = g.pos(); g.save(S1); ys = yaws(g)
    for yv, how in ys.items():
        g.load(S1); set_yaw(g, yv); g.frame(A, 0, 0, 1); g.frame(0, 0, 0, 3); v = g.u16(SLOT); n_eval += 1
        if v == TARGET:
            msg = f"HIT walk {w} -> pos ({x:.4f},{z:.4f}) yaw {a0:04X} cam {cam(g):04X} | {how} -> yaw {yv:04X} | slot {v:04X}"
            print(msg, flush=True); out.write(msg + "\n"); out.flush()
    print(f"done {w} evals {n_eval}", flush=True)
print("finished", n_eval, flush=True); open(SP + f"/srmsearch{os.environ.get('SRMTAG', '')}{os.environ.get('WALKSET', '')}_{part}.cur", "w").write("done")
