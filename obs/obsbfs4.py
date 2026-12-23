"""Observatory angle search v4: no damage. Bombs are out (any hit kills), so the camera has to be moved by sword
recoil off walls. Rules as v3: no Z except while facing 2CA3, no diagonal stick inputs, stick-only ESS, camera
settles after every move, finish = Zora Mask (angle := camera + 0x8000) then a cardinal snap / ESS steps,
on the floor with a still camera, and Link's health never drops.
Moves: GFS swing with the stick held U (snaps to the camera) or with no stick / L / R / D after ESS -8..+8,
and a dry roll from 2CA3.
usage: obsbfs4.py part nparts depth"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from obsbfs3 import *
import obsbfs3
part, nparts, depth = (int(v) for v in sys.argv[1:4])
SWINGD = os.environ.get("SWINGD", "NLRD")
BOMBS = int(os.environ.get("BOMBS", 0))   # BOMBS=n: also "pull a bomb, set it down, shield it" (no damage, Link is pushed back), at most n
def nb(p): return sum(1 for m in p if m.startswith("BombShield"))
def talking(g): return bool(g.u32(LINK + 0xA6C) & 0x20000000)   # stateFlags1 TALKING (e.g. A next to the Scarecrow)
def gswing(g, d):
    """C-down (takes the GFS out if it was put away by a bomb, otherwise an extra plain swing), then the swing.
    No A press: A next to the Scarecrow starts his dialogue, which turns the camera."""
    g.run([(1, GFSB, 0, 0), (40, 0, 0, 0)]); do(g, f"Swing {d}")
def macros(g):
    out = ["Swing U"] + [f"Swing {d} {a:+d}" for d in SWINGD for a in range(-8, 9)]
    if BOMBS: out += [f"BombShield {a:+d}" for a in range(-8, 9)]
    if to_home_steps(g) is not None: out.append("Roll@home")
    return out
def apply(g, m):
    if m.startswith("BombShield"):
        if ess_turn(g, int(m.split()[1])) is None: return False
        g.run([(1, BOMBB, 0, 0), (25, 0, 0, 0), (1, A, 0, 0), (4, 0, 0, 0), (90, R, 0, 0), (20, 0, 0, 0)])
    elif m == "Swing U": gswing(g, "U")
    elif m.startswith("Swing"):
        _, d, a = m.split()
        if ess_turn(g, int(a)) is None: return False
        gswing(g, d)
    else:
        h = to_home_steps(g)
        if h is None or ess_turn(g, h) is None or yaw(g) != HOME: return False
        do(g, "Roll")
    return settle(g) and health(g) >= HP0 and not talking(g)
def dfs(path, d):
    x, y, z, a = g.pos(); key = (a, g.cam(), round(x, 1), round(z, 1))
    f = finish(g)
    if f and path and stable(g):
        msg = f"HIT {' | '.join(path)} | Zora Mask (to {(g.cam() + 0x8000) & 0xFFFF:04X}) | {f}   cam {g.cam():04X} pos ({x:.2f},{y:.2f},{z:.2f}) hp {health(g):02X}"
        print(msg, flush=True); out.write(msg + "\n"); out.flush()
    if d >= depth or seen.get(key, 99) <= d: return
    seen[key] = d; g.save(stk[d])
    for i, m in enumerate(macros(g)):
        if d == 0 and i % nparts != part: continue
        if m.startswith("BombShield") and nb(path) >= BOMBS: continue
        g.load(stk[d])
        if apply(g, m): dfs(path + [m], d + 1)
    if d == 1: print("done", path, len(seen), flush=True)
def main():
    global g, stk, seen, out, HP0
    g = G(ROM); setup(g); g.write(0x801EF4AC + 3, bytes([ZORA])); settle(g); obsbfs3.g = g
    do(g, "Draw"); settle(g); HP0 = health(g)
    nr = int(os.environ.get("ROOTROLLS", 0))   # start with this many dry rolls from 2CA3 (5 reaches the wall)
    for _ in range(nr): do(g, "Roll"); settle(g)
    pid = os.getpid(); stk = [f"/dev/shm/_o4{pid}_{i}.m64" for i in range(depth + 1)]
    seen = {}; out = open(SP + f"/obsbfs4_r{nr}_b{BOMBS}_{part}.txt", "a")
    dfs(["Draw GFS"] + ([f"Roll x{nr}"] if nr else []), 0); print("finished", len(seen), flush=True)
if __name__ == "__main__": main()
