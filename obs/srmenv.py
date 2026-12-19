"""Woods of Mystery SRM grotto warp bench (JP 1.0, user's BizHawk state converted to a native m64p state)."""
import sys, os, struct, math; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "emu"))
from game import *
SP = os.environ["SP"]; ROM = SP + "/rom/jp10.z64"; ST = SP + "/st/" + os.environ.get("SRMSTATE", "srm.st")
TBL = 0x8040D25C; SLOT = TBL + 10          # sEntrances[5] (home.rot.z = 4 -> index 5)
GROTTO = (2.0, -889.0); SAVE_ENTRANCE = 0x801EF460
CAM = PLAY + 0x220 + 0x136
def cam(g): return g.u16(CAM)
def walk_to(g, tx, tz, frames=200, stop=None):
    """hold the stick toward a point (camera-relative), until stop(g) or frames run out"""
    for _ in range(frames):
        x, y, z, a = g.pos()
        want = math.atan2(tx - x, tz - z) * 0x8000 / math.pi
        rel = (want - cam(g)) * math.pi / 0x8000
        g.frame(0, int(round(-math.sin(rel) * 80)), int(round(math.cos(rel) * 80)), 1)
        if stop and stop(g): return True
    return False
def throw(g):
    g.frame(Z, 0, 0, 6); g.frame(Z | A, 0, 0, 1); g.frame(Z, 0, 0, 20); g.frame(0, 0, 0, 10)
