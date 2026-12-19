"""Replay an SRM warp setup with real inputs and record it (steps, watches, input display).
usage: srmvideo.py out.mp4 "U 14;R 6" "snap U" ESSk     (walks; optional snap dir or 'none'; ESS steps +/-)"""
import sys, os, ctypes as C, subprocess, struct, math
os.environ["M64_GFX"] = "video-angrylion-headless.so"; os.environ["M64_RSP"] = "mupen64plus-rsp-cxd4.so"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from srmenv import *
from PIL import Image, ImageDraw, ImageFont
out, walks, snap, essk = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
WALK = dict(U=(0, 80), D=(0, -80), L=(-80, 0), R=(80, 0)); ESSD = dict(U=(0, 20), L=(-20, 0), D=(0, -20), R=(20, 0))
OFF = dict(U=0, L=0x4000, D=0x8000, R=0xC000); NAMES = dict(U="up", D="down", L="left", R="right")
walks = [(w.split()[0], int(w.split()[1])) for w in walks.split(";") if w.strip()]
def sd(a, b): return ((a - b + 0x8000) & 0xFFFF) - 0x8000
steps = [(f"Hold {NAMES[d]} {n} frames, release", ("walk", d, n)) for d, n in walks]
if snap != "none": steps.append((f"ESS snap {NAMES[snap]}", ("snap", snap)))
if essk: steps.append((f"ESS x{abs(essk)} ({'+' if essk > 0 else '-'}0x708 each)", ("ess", essk)))
steps += [("Throw (hold Z, press A)", ("throw",)), ("Walk into the grotto", ("grotto",)), ("Warp", ("wait", 300))]
g = Game(ROM)
fw = C.c_int.in_dll(g.gfx, "harness_w"); fh = C.c_int.in_dll(g.gfx, "harness_h"); buf = (C.c_ubyte * (1024 * 1024 * 4)).in_dll(g.gfx, "harness_frame")
W, H, PW = 640, 480, 340
def font(sz):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"; return ImageFont.truetype(p, sz) if os.path.exists(p) else ImageFont.load_default()
F, FB, FS = font(15), font(18), font(13)
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W + PW}x{H}", "-r", "20", "-i", "-",
                         "-pix_fmt", "yuv420p", "-vcodec", "libx264", "-crf", "20", out], stdin=subprocess.PIPE)
cur = [-1]; orig = g.frame; rec = [False]
def frame(b=0, x=0, y=0, k=1):
    for _ in range(k):
        orig(b, x, y)
        if not rec[0]: continue
        w, h = fw.value, fh.value
        img = Image.frombytes("RGBA", (w, h), bytes(buf[:w * h * 4])).convert("RGB").resize((W, H), Image.NEAREST)
        cv = Image.new("RGB", (W + PW, H), (18, 18, 24)); cv.paste(img, (0, 0)); d = ImageDraw.Draw(cv)
        px, py, pz, f = g.pos()
        d.text((W + 14, 10), "Woods SRM -> Majora's Lair", fill=(255, 255, 255), font=FB)
        for i, (lab, _) in enumerate(steps):
            yy = 42 + i * 25
            col = (255, 220, 90) if i == cur[0] else ((120, 200, 120) if i < cur[0] else (150, 150, 160))
            if i == cur[0]: d.rectangle([W + 6, yy - 3, W + PW - 6, yy + 20], fill=(60, 52, 20))
            d.text((W + 14, yy), f"{i + 1}. {lab}", fill=col, font=F)
        y0 = 42 + len(steps) * 25 + 8
        for j, t in enumerate((f"X  {px:.4f}", f"Y  {py:.4f}", f"Z  {pz:.4f}", f"Angle  {f:04X}", f"Camera  {cam(g):04X}",
                               f"Grotto entrance slot  {g.u16(SLOT):04X}", f"Entrance  {g.u32(SAVE_ENTRANCE) & 0xFFFF:04X}")):
            d.text((W + 14, y0 + j * 18), t, fill=(255, 255, 140) if "slot" in t else (200, 230, 255), font=FS)
        cx, cy, r = W + 270, y0 + 40, 30
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(150, 150, 160), width=2)
        sx, sy = cx + x * r / 80, cy - y * r / 80
        d.line([cx, cy, sx, sy], fill=(200, 200, 210), width=2); d.ellipse([sx - 6, sy - 6, sx + 6, sy + 6], fill=(240, 240, 240))
        for j, (nm, m, c) in enumerate((("A", A, (70, 120, 255)), ("Z", Z, (200, 200, 200)))):
            bx = W + 14 + j * 40
            d.rounded_rectangle([bx, H - 30, bx + 34, H - 8], 5, fill=c if b & m else (45, 45, 55), outline=(120, 120, 130))
            d.text((bx + 12, H - 28), nm, fill=(0, 0, 0) if b & m else (150, 150, 160), font=FS)
        proc.stdin.write(cv.tobytes())
g.frame = frame
g.step(5); g.load(ST); g.step(1); rec[0] = True; g.frame(0, 0, 0, 20)
for i, (lab, act) in enumerate(steps):
    cur[0] = i
    if act[0] == "walk": g.frame(0, *WALK[act[1]], act[2]); g.frame(0, 0, 0, 20)
    elif act[0] == "snap": g.frame(0, *ESSD[act[1]], 30); g.frame(0, 0, 0, 6)
    elif act[0] == "ess":
        m = act[1]; y, c = g.pos()[3], cam(g)
        for dd in "ULDR":
            t = (c + OFF[dd]) & 0xFFFF; diff = sd(t, y)
            if (m > 0 and diff > m * 0x708) or (m < 0 and diff < m * 0x708):
                g.frame(0, *ESSD[dd], abs(m) + 1); break
        g.frame(0, 0, 0, 10)
    elif act[0] == "throw": throw(g)
    elif act[0] == "grotto": walk_to(g, *GROTTO, frames=120)
    else: g.frame(0, 0, 0, act[1])
proc.stdin.close(); proc.wait()
print(out, "slot %04X entrance %04X" % (g.u16(SLOT), g.u32(SAVE_ENTRANCE) & 0xFFFF))
