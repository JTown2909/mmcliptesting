import sys, os, ctypes as C
os.environ["M64_GFX"] = "video-angrylion-headless.so"; os.environ["M64_RSP"] = "mupen64plus-rsp-cxd4.so"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from obsenv import *
from PIL import Image
class GS(G):
    def shot(self, path):
        fw = C.c_int.in_dll(self.gfx, "harness_w"); fh = C.c_int.in_dll(self.gfx, "harness_h")
        buf = (C.c_ubyte * (1024 * 1024 * 4)).in_dll(self.gfx, "harness_frame")
        w, h = fw.value, fh.value
        Image.frombytes("RGBA", (w, h), bytes(buf[:w * h * 4])).convert("RGB").resize((640, 480)).save(path)
