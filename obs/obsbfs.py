"""BFS over observatory macro moves; report sequences after which one final ESS turn gives the target angle.
usage: obsbfs.py part nparts depth [target]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from obsmoves import *
part, nparts, depth = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
TARGET = int(sys.argv[4], 16) if len(sys.argv) > 4 else 0x0814
ESSM = [f"ESS {s}{k}" for s in "LR" for k in range(1, 9)]
MOVES = ESSM + ["Bomb", "Roll", "ZTap", "GSwing U", "GSwing UR", "GSwing UL"] + ["BombRoll 0"] + [f"BombRoll {s}{k}" for s in "LR" for k in range(1, 5)]
def final_ess(a):
    d = ((TARGET - a + 0x8000) & 0xFFFF) - 0x8000
    if d == 0: return ""
    if d % 0x708 == 0 and 1 <= abs(d) // 0x708 <= 8: return f"ESS {'L' if d > 0 else 'R'}{abs(d) // 0x708}"
    return None
g = G(ROM); setup(g); pid = os.getpid(); stk = [f"/dev/shm/_ob{pid}_{i}.m64" for i in range(depth + 1)]
seen = set(); out = open(SP + f"/obsbfs_{part}.txt", "a")
def bombs(p): return sum(1 for m in p if m.startswith("Bomb"))
def dfs(path, d):
    x, y, z, a = g.pos(); key = (a, g.cam(), round(x, 1), round(z, 1))
    fe = final_ess(a)
    if fe is not None:
        msg = f"HIT {' | '.join(path + ([fe] if fe else []))}  -> {TARGET:04X} at ({x:.2f},{y:.2f},{z:.2f})"
        print(msg, flush=True); out.write(msg + "\n"); out.flush()
    if d >= depth or key in seen: return
    seen.add(key); g.save(stk[d])
    for m in MOVES:
        if d == 0 and MOVES.index(m) % nparts != part: continue
        if path and path[-1].startswith("ESS") and m.startswith("ESS"): continue
        if m.startswith("Bomb") and bombs(path) >= 5: continue
        g.load(stk[d]); do(g, m); dfs(path + [m], d + 1)
    if d == 1: print("done", path, flush=True)
dfs([], 0); print("finished", flush=True)
