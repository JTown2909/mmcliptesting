"""Observatory angle search, Z only while facing 2CA3. ESS turns are stick-only (no Z): each tilt frame turns
Link 0x708 toward a camera-relative cardinal and stops there. usage: obsbfs2.py part nparts depth [target]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from obsmoves import *
part, nparts, depth = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
TARGET = int(sys.argv[4], 16) if len(sys.argv) > 4 else 0x0814
HOME = 0x2CA3; STEP = 0x708
ESSD = dict(U=(0, 20), L=(-20, 0), D=(0, -20), R=(20, 0)); OFF = dict(U=0, L=0x4000, D=0x8000, R=0xC000)
def sd(a, b): return ((a - b + 0x8000) & 0xFFFF) - 0x8000          # signed a-b
def ess_turn(g, m):
    """turn by m*0x708 with stick-only ESS; returns the direction used or None"""
    if m == 0: return ""
    y, c = yaw(g), g.cam()
    for d in "ULDR":
        t = (c + OFF[d]) & 0xFFFF; diff = sd(t, y)
        if (m > 0 and diff > m * STEP) or (m < 0 and diff < m * STEP):
            g.run([(abs(m) + 1, 0, *ESSD[d]), (4, 0, 0, 0)])
            return d if yaw(g) == (y + m * STEP) & 0xFFFF else None
    return None
def finish(g):
    """can stick-only ESS (with at most one cardinal snap) reach TARGET from here?"""
    y, c = yaw(g), g.cam()
    d = sd(TARGET, y)
    if d % STEP == 0 and abs(d) // STEP <= 8: return f"ESS {d // STEP:+d}"
    for k in "ULDR":
        t = (c + OFF[k]) & 0xFFFF; d = sd(TARGET, t)
        if d % STEP == 0 and abs(d) // STEP <= 8: return f"snap {k} (to {t:04X}), ESS {d // STEP:+d}"
    return None
def to_home_steps(g):
    d = sd(HOME, yaw(g)); return d // STEP if d % STEP == 0 and abs(d) // STEP <= 8 else None
def macros(g):
    out = [f"Bomb {a:+d}" for a in range(-4, 5)] + ["GSwing U", "GSwing UR"]
    if to_home_steps(g) is not None: out += ["Roll@home"] + [f"BombRoll@home {a:+d}" for a in range(-4, 5)]
    return out
def apply(g, m):
    """returns False if the macro could not be executed as described"""
    if m.startswith("Bomb "):
        if ess_turn(g, int(m.split()[1])) is None: return False
        do(g, "Bomb"); return True
    if m.startswith("GSwing"): do(g, m); return True
    h = to_home_steps(g)
    if h is None or ess_turn(g, h) is None or yaw(g) != HOME: return False
    if m == "Roll@home": do(g, "Roll"); return True
    a = int(m.split()[1])                                  # BombRoll@home a: face home+a, set bomb, back to home, roll
    if ess_turn(g, a) is None: return False
    g.run([(1, BOMBB, 0, 0), (25, 0, 0, 0), (1, A, 0, 0), (6, 0, 0, 0)])
    if ess_turn(g, -a) is None or yaw(g) != HOME: return False
    g.run([(4, Z, 0, 0), (1, Z | A, 0, 0), (20, Z, 0, 0), (70, 0, 0, 0)]); return True
def bombs(p): return sum(1 for m in p if m.startswith("Bomb"))
def dfs(path, d):
    x, y, z, a = g.pos(); key = (a, g.cam(), round(x, 1), round(z, 1), bombs(path))
    f = finish(g)
    if f:
        msg = f"HIT {' | '.join(path)} | {f}   yaw {a:04X} cam {g.cam():04X} pos ({x:.2f},{z:.2f}) hp {health(g):02X}"
        print(msg, flush=True); out.write(msg + "\n"); out.flush()
    if d >= depth or key in seen: return
    seen.add(key); g.save(stk[d])
    for i, m in enumerate(macros(g)):
        if d == 0 and i % nparts != part: continue
        if m.startswith("Bomb") and bombs(path) >= 5: continue
        g.load(stk[d])
        if apply(g, m): dfs(path + [m], d + 1)
    if d == 1: print("done", path, flush=True)
def main():
    global g, stk, seen, out
    g = G(ROM); setup(g); pid = os.getpid(); stk = [f"/dev/shm/_oc{pid}_{i}.m64" for i in range(depth + 1)]
    seen = set(); out = open(SP + f"/obsbfs2_{part}.txt", "a")
    dfs([], 0); print("finished", flush=True)
if __name__ == "__main__": main()
