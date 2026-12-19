"""Check a wall-start setup from many points along the same wall (x fixed, z varied).
usage: srmwallcheck.py "D 12;L 17" [snap ESSk]   (SRMSTATE = the wall state)"""
import sys, os, struct; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from srmenv import *
DIRS = dict(U=(0, 80), D=(0, -80), L=(-80, 0), R=(80, 0)); ESSD = dict(U=(0, 20), L=(-20, 0), D=(0, -20), R=(20, 0))
OFF = dict(U=0, L=0x4000, D=0x8000, R=0xC000)
walks = [(w.split()[0], int(w.split()[1])) for w in sys.argv[1].split(";") if w.strip()]
snap = sys.argv[2] if len(sys.argv) > 2 else "none"; essk = int(sys.argv[3]) if len(sys.argv) > 3 else 0
def sd(a, b): return ((a - b + 0x8000) & 0xFFFF) - 0x8000
g = Game(ROM); g.step(5); g.load(ST); g.step(1); x0, y0, z0, a0 = g.pos(); base = "/dev/shm/_wc%d.m64" % os.getpid(); g.save(base)
ok = 0; dzs = [0, -30, -15, -8, 8, 15, 30, 45, -45, 60]
for dz in dzs:
    g.load(base)
    for off, v in ((0x2C, z0 + dz), (0x110, z0 + dz)): g.write(LINK + off, struct.pack(">f", v))
    g.frame(0, 0, 80, 30); g.frame(0, 0, 0, 20)        # press back into the wall (camera-up) to re-settle there
    xs, _, zs, ys = g.pos(); cs = cam(g)
    for d, n in walks: g.frame(0, *DIRS[d], n); g.frame(0, 0, 0, 20)
    if snap != "none": g.frame(0, *ESSD[snap], 30); g.frame(0, 0, 0, 6)
    if essk:
        y, c = g.pos()[3], cam(g)
        for dd in "ULDR":
            t = (c + OFF[dd]) & 0xFFFF; diff = sd(t, y)
            if (essk > 0 and diff > essk * 0x708) or (essk < 0 and diff < essk * 0x708): g.frame(0, *ESSD[dd], abs(essk) + 1); break
        g.frame(0, 0, 0, 6)
    g.frame(A, 0, 0, 1); g.frame(0, 0, 0, 3); v = g.u16(SLOT); ok += v == 0x0200
    x, y, z, a = g.pos()
    print(f"dz {dz:+4d}: wall pos x {xs:.4f} z {zs:.2f} yaw {ys:04X} cam {cs:04X} -> end ({x:.4f},{z:.3f}) yaw {a:04X} slot {v:04X} {'OK' if v == 0x200 else ''}", flush=True)
print(f"{ok}/{len(dzs)} spots reach 0200")
