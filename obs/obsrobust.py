"""Check a v3 route from several start spots near the state's spot (same 2CA3 facing, camera reset with a
Z tap at 2CA3) and with extra waits between steps. usage: obsrobust.py "Bomb +3 | GSwing U | ..." """
import sys, os, struct, random; route = sys.argv[1].split(" | "); sys.argv = ["x"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import obsbfs3 as B
g = B.G(B.ROM); B.setup(g); g.write(0x801EF4AC + 3, bytes([B.ZORA])); B.settle(g)
x0, y0, z0, _ = g.pos(); base = "/dev/shm/_rb%d.m64" % os.getpid(); g.save(base)
def place(dx, dz):
    g.load(base)
    for off, v in ((0x24, x0 + dx), (0x2C, z0 + dz)): g.write(B.LINK + off, struct.pack(">f", v))
    g.run([(3, 0, 0, 0)]); g.target_untarget_snap(); B.settle(g)        # Z tap while facing 2CA3: camera behind Link
def run(waits):
    for m, w in zip(route, waits):
        if not B.apply(g, m): return None, "step failed: " + m
        if w: g.run([(w, 0, 0, 0)])
    c = g.cam(); g.run([(2, B.R_CBUTTON, 0, 0), (140, 0, 0, 0)]); B.settle(g)
    t = (c + 0x8000) & 0xFFFF
    if B.yaw(g) != t: return None, f"mask gave {B.yaw(g):04X} (camera {c:04X})"
    f = B.finish(g)                                   # recompute with Zora camera
    return f, f"cam {c:04X} mask {B.yaw(g):04X} pos ({g.pos()[0]:.1f},{g.pos()[1]:.1f},{g.pos()[2]:.1f})"
random.seed(2); ok = tot = 0
spots = [(0, 0), (2, 0), (-2, 0), (0, 2), (0, -2), (5, 5), (-5, -5), (5, -5), (-5, 5), (10, 0), (0, 10), (-10, 0), (0, -10)]
for dx, dz in spots:
    for trial in range(2):
        place(dx, dz); waits = [0] * len(route) if trial == 0 else [random.randint(0, 60) for _ in route]
        f, info = run(waits); tot += 1; ok += f is not None
        print(f"spot ({dx:+d},{dz:+d}) {'waits' if trial else 'nowait'}: {'OK  ' + f if f else 'FAIL'}  {info}", flush=True)
print(f"{ok}/{tot} OK")
