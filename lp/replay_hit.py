import sys; sys.path.insert(0, ".")
from lpsteps import *
P = sys.argv[1].split(" | ")
g = G(ROM); g.load(LP); g.run([(2, 0, 0, 0)])
x, y, z, f = g.pos(); print(f"entry ({x:.4f},{z:.4f}) facing {f:04X} cam {g.cam():04X}")
for a in P:
    step(g, a); x, y, z, f = g.pos(); print(f"{a:28s} -> ({x:.4f},{z:.4f}) facing {f:04X} cam {g.cam():04X}")
g.save("/dev/shm/_hit.m64")
for fin in ("tap", "holdz"):
    for e in range(4):
        g.load("/dev/shm/_hit.m64"); ok = (final_z if fin == "holdz" else final)(g, e)
        print(fin, "Up", 4 + e, "CLIP" if ok else "no")
