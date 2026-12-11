import sys, struct; sys.path.insert(0, ".")
from lpfinal import *
g = G(ROM); g.load(LP); g.run([(2, 0, 0, 0)]); g.save("/dev/shm/_lpf0.m64")
def h2f(h): return struct.unpack(">f", bytes.fromhex(h))[0]
def variants():
    # candidate interpretations of "hold z": Z held from the target press through the walk and the spin
    yield "Z, settle, Up4 + A (Z held)", lambda e, tr: g.run([(1, Z, 0, 0)] + [(20, Z, 0, 0)] + [(4 + e, Z, 0, 80), (25, Z | A, 0, 80)], tr)
    yield "Z, settle, Up4, A (Z released at A)", lambda e, tr: g.run([(1, Z, 0, 0)] + [(20, Z, 0, 0)] + [(4 + e, Z, 0, 80), (25, A, 0, 80)], tr)
    yield "Z 6, Up4 + A (Z held)", lambda e, tr: g.run([(6, Z, 0, 0), (4 + e, Z, 0, 80), (25, Z | A, 0, 80)], tr)
cells_yes = [("C4B3A0FD", "43BE65E4"), ("C4B3A126", "43BE5000"), ("C4B3A178", "43BE3F7F")]
cells_no = [("C4B3A704", "43BE5D01")]
for name, fn in variants():
    res = []
    for xh, zh in cells_yes + cells_no:
        place(g, h2f(xh), h2f(zh), 0x0400); tr = []; fn(0, tr)
        res.append(any(s[0] < -1438 and s[2] > 430 for s in tr))
    print(f"{name:40s} sheet-yes cells: {res[:3]}  current-setup point: {res[3]}")
