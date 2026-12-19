import sys, os, struct; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from srmenv import *
v = int(sys.argv[1], 16); shot = sys.argv[2] if len(sys.argv) > 2 else None
if shot: os.environ["M64_GFX"] = "video-angrylion-headless.so"; os.environ["M64_RSP"] = "mupen64plus-rsp-cxd4.so"
g = Game(ROM); g.step(5); g.load(ST); g.step(1); throw(g); g.write(SLOT, struct.pack(">H", v))
walk_to(g, *GROTTO, frames=120); g.frame(0, 0, 0, 400)
x, y, z, a = g.pos(); print(f"{v:04X}: save.entrance {g.u32(SAVE_ENTRANCE):08X} link ({x:.1f},{y:.1f},{z:.1f}) yaw {a:04X}", flush=True)
if shot:
    import ctypes as C; from PIL import Image
    fw = C.c_int.in_dll(g.gfx, "harness_w"); fh = C.c_int.in_dll(g.gfx, "harness_h"); buf = (C.c_ubyte * (1024 * 1024 * 4)).in_dll(g.gfx, "harness_frame")
    w, h = fw.value, fh.value; Image.frombytes("RGBA", (w, h), bytes(buf[:w * h * 4])).convert("RGB").resize((640, 480)).save(shot)
