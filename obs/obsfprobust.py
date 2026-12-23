"""Check the first-person route from start spots around the state's spot, with and without random waits.
Route: snap U, ESS +5, first person (C-up, C-up), Zora Mask (or with NOMASK=1 a snap D), ESS +8 -> 0814."""
import sys, os, random; sys.argv = ["x", "0", "1", "0"]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from obsfp import *
g = G(ROM); random.seed(5); ok = tot = 0; T = "/dev/shm/_fpr%d.m64" % os.getpid()
spots = [(0, 0), (2, 0), (-2, 0), (0, 2), (0, -2), (5, 5), (-5, -5), (5, -5), (-5, 5), (10, 0), (0, 10), (-10, 0), (0, -10), (20, 20), (-20, 20)]
for dx, dz in spots:
    for trial in range(2):
        root(g, dx, dz); hp0 = health(g); w = (lambda: g.run([(random.randint(1, 60), 0, 0, 0)])) if trial else (lambda: None)
        snap(g, "U"); a = yaw(g); w(); ess_turn(g, 5); b = yaw(g); w(); fp(g); c = g.cam(); w()
        (snap(g, 'D') if NOMASK else (g.run([(2, R_CBUTTON, 0, 0), (140, 0, 0, 0)]), settle(g))); z = yaw(g); w(); ess_turn(g, 8); settle(g)
        good = yaw(g) == 0x0814 and health(g) >= hp0 and not talking(g); ok += good; tot += 1
        print(f"spot ({dx:+d},{dz:+d}) {'waits ' if trial else 'nowait'}: {'OK  ' if good else 'MISS'} snap {a:04X} ess {b:04X} fp cam {c:04X} {'snapD' if NOMASK else 'zora'} {z:04X} final {yaw(g):04X} hp {health(g):02X}", flush=True)
print(f"{ok}/{tot} OK")
