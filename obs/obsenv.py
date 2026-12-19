"""Observatory bottom floor test bench, from the user's bottom-floor.kzs: human Link at 2CA3,
bombs on C-left, Great Fairy's Sword on C-down (no memory edits)."""
import sys, os, struct; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "cmg"))
from prims import *
OBS = SP + "/st/bottom-floor.m64"
GFSB, BOMBB = D_CBUTTON, L_CBUTTON
def setup(g, settle=3):
    g.load(OBS); g.run([(settle, 0, 0, 0)])
def yaw(g): return g.u16(LINK + 0xBE)
def health(g): return g.u16(0x801EF496)
