"""Observatory angle search v3. Rules: no Z except while facing 2CA3, no diagonal stick inputs, stick-only ESS,
camera allowed to settle after every move, finish with the Zora Mask (angle := camera + 0x8000) then cardinal ESS
snaps / ESS steps. A finish counts only if Link stands on the floor (y = -480) and the camera stays put.
usage: obsbfs3.py part nparts depth [target]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from obsmoves import *
part, nparts, depth = (int(v) for v in sys.argv[1:4]) if len(sys.argv) > 3 else (0, 1, 0)
TARGET = int(sys.argv[4], 16) if len(sys.argv) > 4 else 0x0814
HOME = 0x2CA3; STEP = 0x708; FLOOR = -480.0; ZORA = 0x50
ESSD = dict(U=(0, 20), L=(-20, 0), D=(0, -20), R=(20, 0)); OFF = dict(U=0, L=0x4000, D=0x8000, R=0xC000)
def sd(a, b): return ((a - b + 0x8000) & 0xFFFF) - 0x8000
def settle(g, quiet=20, cap=300):
    """idle until the camera has not changed for `quiet` frames"""
    last, same = g.cam(), 0
    for _ in range(cap):
        g.run([(1, 0, 0, 0)]); c = g.cam()
        same = same + 1 if c == last else 0; last = c
        if same >= quiet: return True
    return False
def ess_turn(g, m):
    if m == 0: return ""
    y, c = yaw(g), g.cam()
    for d in "ULDR":
        t = (c + OFF[d]) & 0xFFFF; diff = sd(t, y)
        if (m > 0 and diff > m * STEP) or (m < 0 and diff < m * STEP):
            g.run([(abs(m) + 1, 0, *ESSD[d]), (4, 0, 0, 0)])
            return d if yaw(g) == (y + m * STEP) & 0xFFFF else None
    return None
def finish(g):
    """after the Zora Mask (angle = camera + 0x8000): one cardinal snap (or none) then ESS steps"""
    c = g.cam(); best = None
    for k in "DULR":
        t = (c + OFF[k]) & 0xFFFF; d = sd(TARGET, t)
        if d % STEP == 0 and abs(d) // STEP <= 8:
            s = ("" if k == "D" else f"snap {k} (to {t:04X}), ") + f"ESS {d // STEP:+d}"
            if best is None or len(s) < len(best): best = s
    return best
def to_home_steps(g):
    d = sd(HOME, yaw(g)); return d // STEP if d % STEP == 0 and abs(d) // STEP <= 8 else None
def macros(g):
    out = [f"Bomb {a:+d}" for a in range(-8, 9)] + ["GSwing U"]
    if to_home_steps(g) is not None: out += ["Roll@home"] + [f"BombRoll@home {a:+d}" for a in range(-6, 7)]
    return out
def apply(g, m):
    if m.startswith("Bomb "):
        if ess_turn(g, int(m.split()[1])) is None: return False
        do(g, "Bomb")
    elif m == "GSwing U": do(g, m)
    else:
        h = to_home_steps(g)
        if h is None or ess_turn(g, h) is None or yaw(g) != HOME: return False
        if m == "Roll@home": do(g, "Roll")
        else:
            a = int(m.split()[1])
            if ess_turn(g, a) is None: return False
            g.run([(1, BOMBB, 0, 0), (25, 0, 0, 0), (1, A, 0, 0), (6, 0, 0, 0)])
            if ess_turn(g, -a) is None or yaw(g) != HOME: return False
            g.run([(4, Z, 0, 0), (1, Z | A, 0, 0), (20, Z, 0, 0), (70, 0, 0, 0)])
    return settle(g)
def stable(g):
    """on the floor, and the camera does not move during another 90 idle frames"""
    if abs(g.pos()[1] - FLOOR) > 0.01: return False
    c = g.cam(); g.save("/dev/shm/_st%d.m64" % os.getpid()); g.run([(90, 0, 0, 0)]); ok = g.cam() == c
    g.load("/dev/shm/_st%d.m64" % os.getpid()); return ok
def bombs(p): return sum(1 for m in p if m.startswith("Bomb"))
def dfs(path, d):
    x, y, z, a = g.pos(); key = (a, g.cam(), round(x, 1), round(z, 1), bombs(path))
    f = finish(g)
    if f and path and stable(g):
        msg = f"HIT {' | '.join(path)} | Zora Mask (to {(g.cam() + 0x8000) & 0xFFFF:04X}) | {f}   cam {g.cam():04X} pos ({x:.2f},{y:.2f},{z:.2f}) hp {health(g):02X}"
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
    g = G(ROM); setup(g); g.write(0x801EF4AC + 3, bytes([ZORA])); settle(g)
    pid = os.getpid(); stk = [f"/dev/shm/_od{pid}_{i}.m64" for i in range(depth + 1)]
    seen = set(); out = open(SP + f"/obsbfs3_{part}.txt", "a")
    dfs([], 0); print("finished", flush=True)
if __name__ == "__main__": main()
