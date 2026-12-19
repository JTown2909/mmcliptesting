"""Find consistent carrying spots: hold cardinal directions long enough to stop against walls, from perturbed
starts; a spot is consistent if every start ends bit-identical. usage: srmspots.py "U 120;L 120" """
import sys, os, struct, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from srmenv import *
DIRS = dict(U=(0, 80), D=(0, -80), L=(-80, 0), R=(80, 0))
seq = [(w.split()[0], int(w.split()[1])) for w in sys.argv[1].split(";")]
PERT = [(0, 0), (8, 0), (-8, 0), (0, 8), (0, -8), (5, 5), (-5, 5)]
g = Game(ROM); g.step(5); g.load(ST); g.step(1); x0, y0, z0, _ = g.pos(); base = "/dev/shm/_sp%d.m64" % os.getpid(); g.save(base)
res = []
for dx, dz in PERT:
    g.load(base)
    for off, v in ((0x24, x0 + dx), (0x2C, z0 + dz)): g.write(LINK + off, struct.pack(">f", v))
    g.frame(0, 0, 0, 3)
    for d, n in seq: g.frame(0, *DIRS[d], n); g.frame(0, 0, 0, 20)
    x, y, z, a = g.pos()
    res.append(dict(p=[dx, dz], x=x, y=y, z=z, yaw=a, cam=cam(g), held=g.u32(LINK + 0x34C) != 0,
                    xb=struct.pack(">f", x).hex(), zb=struct.pack(">f", z).hex()))
same = len({(r["xb"], r["zb"], r["yaw"], r["cam"]) for r in res}) == 1
print(json.dumps(dict(seq=sys.argv[1], consistent=same, held=all(r["held"] for r in res), first=res[0],
                      spread=[(round(r["x"], 3), round(r["z"], 3), "%04X" % r["yaw"], "%04X" % r["cam"]) for r in res])), flush=True)
