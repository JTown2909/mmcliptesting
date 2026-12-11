import sys, struct; sys.path.insert(0, ".")
from lpfinal import *
g = G(ROM); g.load(LP); g.run([(2, 0, 0, 0)]); g.save("/dev/shm/_lpf0.m64")
f = int(sys.argv[1], 16)
xs = [-1437.35 + i * 0.005 for i in range(81)]
for k in range(0, 23, 2):
    z = 380.43604 + 0.02 * k
    line = ""
    for x in xs:
        place(g, x, z, f); line += "#" if final(g, 0) else "."
    print(f"{z:.5f} {line}", flush=True)
print("x from -1437.350 step 0.005 (col 26 = -1437.220, col 60 = -1437.050)")
