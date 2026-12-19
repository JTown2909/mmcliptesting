"""Screenshot + Link/camera readout from a native state. usage: obsshot.py STATE OUT.png [idle_frames]"""
import sys, os, ctypes as C
os.environ["M64_GFX"] = "video-angrylion-headless.so"; os.environ["M64_RSP"] = "mupen64plus-rsp-cxd4.so"
sys.path.insert(0, "../cmg")
from prims import *
from PIL import Image
g = G(ROM); g.load(sys.argv[1]); g.run([(int(sys.argv[3]) if len(sys.argv) > 3 else 3, 0, 0, 0)])
fw = C.c_int.in_dll(g.gfx, "harness_w"); fh = C.c_int.in_dll(g.gfx, "harness_h")
buf = (C.c_ubyte * (1024 * 1024 * 4)).in_dll(g.gfx, "harness_frame")
w, h = fw.value, fh.value
Image.frombytes("RGBA", (w, h), bytes(buf[:w * h * 4])).convert("RGB").resize((640, 480)).save(sys.argv[2])
x, y, z, a = g.pos(); print(f"pos ({x:.3f},{y:.3f},{z:.3f}) facing {a:04X} cam {g.cam():04X}")
