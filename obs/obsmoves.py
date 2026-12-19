"""Macro moves for the observatory angle search (no targeting)."""
from obsenv import *
STICK = dict(U=(0, 80), UL=(-56, 56), UR=(56, 56), L=(-80, 0), R=(80, 0), D=(0, -80), DL=(-56, -56), DR=(56, -56))
def drawn(g): return g.u8(LINK + 0x14B) if False else None   # (unused)
def do(g, m):
    if m.startswith("ESS"):                        # "ESS L3"
        g.run(ess(int(m[5:]), m[4] == "L")); g.run([(4, 0, 0, 0)])
    elif m == "Bomb":                              # pull a bomb, set it down, stand still until the knockback ends
        g.run([(1, BOMBB, 0, 0), (25, 0, 0, 0), (1, A, 0, 0), (75, 0, 0, 0)])
    elif m == "Draw":                              # take out / put away the Great Fairy's Sword
        g.run([(1, GFSB, 0, 0), (40, 0, 0, 0)])
    elif m == "Away":
        g.run([(1, A, 0, 0), (30, 0, 0, 0)])
    elif m == "GSwingU":                            # put the GFS away if out, take it out, swing with Up held
        g.run([(1, A, 0, 0), (30, 0, 0, 0), (1, GFSB, 0, 0), (40, 0, 0, 0)]); do(g, "Swing U")
    elif m.startswith("Swing"):                    # "Swing U": GFS swing with the stick held 7 frames
        d = m.split()[1]; sx, sy = STICK[d] if d != "N" else (0, 0)
        g.run([(1, GFSB, sx, sy), (6, 0, sx, sy), (40, 0, 0, 0)])
    elif m == "Roll":                              # dry roll: hold Z (nothing to lock onto), press A
        g.run([(4, Z, 0, 0), (1, Z | A, 0, 0), (20, Z, 0, 0), (15, 0, 0, 0)])
    elif m.startswith("BombRoll"):                 # "BombRoll L2": set a bomb down, ESS (optional), dry roll, get blown back
        g.run([(1, BOMBB, 0, 0), (25, 0, 0, 0), (1, A, 0, 0), (4, 0, 0, 0)])
        k = m.split()[1] if " " in m else "0"
        if k != "0": g.run(ess(int(k[1:]), k[0] == "L"))
        else: g.run([(12, 0, 0, 0)])
        g.run([(4, Z, 0, 0), (1, Z | A, 0, 0), (20, Z, 0, 0), (70, 0, 0, 0)])
    elif m.startswith("GSwing"):                   # "GSwing UR": put GFS away if out, take it out, swing with the stick held
        g.run([(1, A, 0, 0), (30, 0, 0, 0), (1, GFSB, 0, 0), (40, 0, 0, 0)]); do(g, "Swing " + m.split()[1])
    elif m == "ZTap":                              # tap Z: camera swings behind Link
        g.target_untarget_snap()
    else: raise ValueError(m)
