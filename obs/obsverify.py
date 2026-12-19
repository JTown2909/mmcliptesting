"""Replay a search hit from the entry state and perform the final snap/ESS for real.
usage: obsverify.py "Bomb -4 | Bomb +3 | ..." [snapdir] essN   (prints the yaw after every step)"""
import sys, os; sys.argv_save = list(sys.argv); sys.argv = ["x", "0", "1", "0"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import obsbfs2 as B
args = sys.argv_save[1:]; seq = args[0].split(" | ")
g = B.G(B.ROM); B.setup(g)
for m in seq:
    ok = B.apply(g, m); x, y, z, a = g.pos()
    print(f"{m:22s} ok={ok} yaw {a:04X} cam {g.cam():04X} pos ({x:.2f},{z:.2f}) hp {B.health(g):02X}")
rest = args[1:]
if len(rest) == 2:
    d = rest[0]; g.run([(30, 0, *B.ESSD[d]), (4, 0, 0, 0)]); print(f"snap {d}: yaw {B.yaw(g):04X}")
n = int(rest[-1]); r = B.ess_turn(g, n); print(f"ESS {n:+d} via {r}: yaw {B.yaw(g):04X}  -> {'OK' if B.yaw(g) == B.TARGET else 'MISS'}")
