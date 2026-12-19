"""Observatory bottom floor test bench: human Link, Great Fairy's Sword on C-left, bombs on C-down, facing set to START."""
import sys, os, struct; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "cmg"))
from prims import *
OBS = SP + "/st/observatory.m64"
ITEMS = 0x801EF4D0; BTN_HUMAN = 0x801EF4AC; CSLOTS = 0x801EF4BC
GFS = 0x10
def w8(g, a, v): g.write(a, bytes([v]))
def w16(g, a, v): g.write(a, struct.pack(">H", v & 0xFFFF))
def set_yaw(g, v):
    for off in (0x32, 0xBE, 0xAD4): w16(g, LINK + off, v)
def setup(g, yaw=0x2CA3, settle=20):
    g.load(OBS); g.run([(3, 0, 0, 0)])
    w8(g, ITEMS + GFS, GFS)
    w8(g, BTN_HUMAN + 1, GFS); w8(g, CSLOTS + 1, GFS)      # C-left: Great Fairy's Sword
    w8(g, BTN_HUMAN + 2, 0x06); w8(g, CSLOTS + 2, 0x06)    # C-down: bombs
    set_yaw(g, yaw); g.run([(settle, 0, 0, 0)])
def yaw(g): return g.u16(LINK + 0xBE)
GFSB, BOMBB = L_CBUTTON, D_CBUTTON
