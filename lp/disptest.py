"""Check that move displacement depends only on facing (not position) on open floor, and that turns don't move Link."""
import sys; sys.path.insert(0, ".")
from lpfinal import *
g = G(ROM); g.load(LP); g.run([(2, 0, 0, 0)]); g.save("/dev/shm/_lpf0.m64")
P = [(-1437.20, 380.70), (-1470.0, 378.0), (-1455.0, 300.0), (-1440.0, 420.0)]
for f in (0x0008, 0x4008, 0x8408, 0xC1F8, 0x0400):
    for m in ["SidehopL", "ScootFwd", "Backflip", "ZSpinU", "ScootL1", "ESS Lx1", "ESS Rx3", "SpinInPlace x1", "Tap L"]:
        row = []
        for x, z in P:
            place(g, x, z, f); x0, _, z0, f0 = g.pos(); do(g, m); x1, _, z1, f1 = g.pos()
            row.append(f"({x1-x0:+.4f},{z1-z0:+.4f},{(f1-f0)&0xFFFF:04X})")
        print(f"{f:04X} {m:15s}", " ".join(row), flush=True)
