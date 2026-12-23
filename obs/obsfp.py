"""Observatory angle search v5: no damage, camera moved only by first-person view (C-up in, C-up out puts the
camera behind Link). Rules: no Z except while facing 2CA3, no diagonals, stick only for ESS steps and cardinal
ESS snaps, finish = Zora Mask (angle := camera + 0x8000; skipped with NOMASK=1) then one snap or none, then ESS steps, all checked by
actually doing them (yaw must read 0814).
Macro: [snap U/L/D/R or none] + ESS k (-8..8) + first person.  Breadth first, one node per (yaw, camera).
The room's one-time Tatl message is used up at the root (C-up at 2CA3, closed with C-up, angle and camera put back
with a Z tap at 2CA3), as in the user's run where C-up goes straight to first person.
usage: obsfp.py part nparts maxdepth [spot dx dz]   (part/nparts split each depth's nodes)"""
import sys, os, struct; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from obsbfs3 import *
SNAPS = ["", "U", "L", "D", "R"]
def talking(g): return bool(g.u32(LINK + 0xA6C) & 0x20000000)
def fp(g):
    g.run([(1, U_CBUTTON, 0, 0), (20, 0, 0, 0)])
    if not g.u32(LINK + 0xA6C) & 0x00100000: return False     # not in first person
    g.run([(1, U_CBUTTON, 0, 0), (10, 0, 0, 0)]); return settle(g) and not talking(g)
def snap(g, d): g.run([(30, 0, *ESSD[d]), (4, 0, 0, 0)]); settle(g)
def apply(g, m):
    s, k = m
    if s: snap(g, s)
    if k and ess_turn(g, k) is None: return False
    return fp(g)
def name(m): return " + ".join(x for x in ((f"snap {m[0]}" if m[0] else ""), (f"ESS {m[1]:+d}" if m[1] else ""), "first person") if x)
def root(g, dx=0, dz=0):
    setup(g); g.write(0x801EF4AC + 3, bytes([ZORA])); settle(g)
    if dx or dz:
        x0, _, z0, _ = g.pos()
        for off, v in ((0x24, x0 + dx), (0x2C, z0 + dz)): g.write(LINK + off, struct.pack(">f", v))
        g.run([(3, 0, 0, 0)])
    g.run([(1, U_CBUTTON, 0, 0), (40, 0, 0, 0)])                # Tatl's one-time message
    for _ in range(20):
        if not talking(g): break
        g.run([(1, U_CBUTTON, 0, 0), (20, 0, 0, 0)])
    g.run([(40, 0, 0, 0)]); g.write(LINK + 0xBE, struct.pack(">H", HOME)); g.write(LINK + 0x32, struct.pack(">H", HOME))
    g.run([(3, 0, 0, 0)]); g.target_untarget_snap(); settle(g)
    assert yaw(g) == HOME and not talking(g), (hex(yaw(g)), talking(g))
NOMASK = bool(int(os.environ.get("NOMASK", 0)))   # NOMASK=1: no transformation mask; finish = snap or none, then ESS
def try_finish(g, tmp):
    """(Zora Mask unless NOMASK) then each snap option then the ESS steps; returns the finish text or None"""
    if not NOMASK: g.run([(2, R_CBUTTON, 0, 0), (140, 0, 0, 0)]); settle(g)
    g.save(tmp); zy = yaw(g)
    for s in SNAPS:
        g.load(tmp)
        if s: snap(g, s)
        d = sd(TARGET, yaw(g))
        if d % STEP or abs(d) // STEP > 8: continue
        if d and ess_turn(g, d // STEP) is None: continue
        settle(g)
        if yaw(g) == TARGET: return ("" if NOMASK else f"Zora Mask (to {zy:04X}) | ") + (f"snap {s} (to {(g.cam() + OFF[s]) & 0xFFFF:04X}) | " if s else "") + f"ESS {d // STEP:+d}"
    return None
def run_path(g, path):
    for m in path:
        if not apply(g, m): return False
    return True
if __name__ == "__main__":
    part, nparts, depth = (int(v) for v in sys.argv[1:4]); dx = dz = 0
    if len(sys.argv) > 6 and sys.argv[4] == "spot": dx, dz = float(sys.argv[5]), float(sys.argv[6])
    g = G(ROM); root(g, dx, dz); pid = os.getpid()
    R = f"/dev/shm/_fp{pid}_root.m64"; T = f"/dev/shm/_fp{pid}_t.m64"; g.save(R)
    seen = {(yaw(g), g.cam())}; frontier = [()]
    print(f"root yaw {yaw(g):04X} cam {g.cam():04X}", flush=True)
    MAC = [(s, k) for s in SNAPS for k in range(-8, 9)]
    for d in range(1, depth + 1):
        nxt = []; hits = 0
        for i, path in enumerate(frontier):
            if d == depth and i % nparts != part: continue      # only the last depth is split (earlier ones are cheap)
            g.load(R)
            if not run_path(g, path): continue
            g.save(T + "n")
            for m in MAC:
                g.load(T + "n")
                if not apply(g, m): continue
                key = (yaw(g), g.cam())
                if key in seen: continue
                seen.add(key); p2 = path + (m,); c = g.cam()
                cands = [(c + OFF[s]) & 0xFFFF for s in "DULR"] + ([yaw(g)] if NOMASK else [])
                if any(sd(TARGET, t) % STEP == 0 and abs(sd(TARGET, t)) <= 8 * STEP for t in cands):
                    f = try_finish(g, T)
                    if f: hits += 1; print(f"HIT d{d} " + " | ".join(name(x) for x in p2) + f" | {f}   cam {c:04X}", flush=True)
                nxt.append(p2)
        frontier = nxt
        print(f"depth {d}: {len(frontier)} new nodes, {len(seen)} seen, {hits} hits", flush=True)
        if hits: break
