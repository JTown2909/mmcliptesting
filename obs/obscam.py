"""Observatory 0814, no damage: camera-novelty BFS. Same moves/rules as obsbfs4 (shielded bombs, GFS swings after
ESS, dry roll from 2CA3; Z only at 2CA3, no diagonals, no A next to the Scarecrow, never talking, never hurt).
Instead of every path, keep one path per (camera, 16-unit position cell): the camera only moves on a few events
(sword recoil off walls, ...), so this spreads over the reachable camera values far faster than plain DFS.
Each node is replayed from the root. usage: obscam.py part nparts maxdepth"""
import sys, os, collections; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
part, nparts, maxd = (int(v) for v in sys.argv[1:4]); sys.argv = sys.argv[:1] + ["0", "1", "1"]
import obsbfs4 as B4, obsbfs3
from obsbfs3 import *
CELL = float(os.environ.get("CELL", 16))
def main():
    g = G(ROM); setup(g); g.write(0x801EF4AC + 3, bytes([ZORA])); settle(g); obsbfs3.g = g
    do(g, "Draw"); settle(g); B4.HP0 = health(g)
    root = f"/dev/shm/_oc{os.getpid()}_root.m64"; tmp = f"/dev/shm/_oc{os.getpid()}_n.m64"; g.save(root)
    out = open(SP + f"/obscam_{part}.txt", "a")
    def key(): x, y, z, a = g.pos(); return (g.cam(), round(x / CELL), round(z / CELL))
    seen = {key()}; cams = {g.cam()}; q = collections.deque([[]]); n = 0
    while q:
        path = q.popleft()
        if len(path) >= maxd: continue
        g.load(root)
        if not all(B4.apply(g, m) for m in path): continue
        g.save(tmp)
        for i, m in enumerate(B4.macros(g)):
            if not path and i % nparts != part: continue
            if m.startswith("BombShield") and B4.nb(path) >= B4.BOMBS: continue
            g.load(tmp)
            if not B4.apply(g, m): continue
            x, y, z, a = g.pos()
            if abs(y - FLOOR) > 0.01: continue
            k = key(); n += 1
            if k in seen: continue
            seen.add(k); p2 = path + [m]; q.append(p2)
            if g.cam() not in cams:
                cams.add(g.cam()); print(f"cam {g.cam():04X} ({len(cams)}) d{len(p2)} {' | '.join(p2)}", flush=True)
            f = finish(g)
            if f and stable(g) and not B4.talking(g):
                msg = f"HIT Draw GFS | {' | '.join(p2)} | Zora Mask (to {(g.cam() + 0x8000) & 0xFFFF:04X}) | {f}   cam {g.cam():04X} pos ({x:.2f},{y:.2f},{z:.2f}) hp {health(g):02X}"
                print(msg, flush=True); out.write(msg + "\n"); out.flush()
        if len(seen) % 50 == 0: print(f"  nodes {len(seen)} queue {len(q)} moves {n} cams {len(cams)}", flush=True)
    print("finished", len(seen), len(cams), flush=True)
main()
