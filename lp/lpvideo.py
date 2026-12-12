"""Real game footage (angrylion + cxd4 LLE RSP) of a laundry-pool setup, with a simplified step list
beside the picture (current step highlighted). usage: lpvideo.py out.mp4 title  (steps defined below)"""
import sys, os, ctypes as C, subprocess
os.environ["M64_GFX"] = "video-angrylion-headless.so"; os.environ["M64_RSP"] = "mupen64plus-rsp-cxd4.so"
sys.path.insert(0, ".")
from lpsteps import *
from PIL import Image, ImageDraw, ImageFont
out, title = sys.argv[1], sys.argv[2]
UPN = int(sys.argv[4]) if len(sys.argv) > 4 else 5; HOLDZ = len(sys.argv) > 5 and sys.argv[5] == "holdz"
STEPS = [("ESS left x7", "ESS Lx7"), ("Backflip", "Backflip"), ("Shield scoot left", "ScootL1"),
         ("ESS left x8", "ESS Lx8"), ("Shield scoot right", "ScootR1"), ("Shield turn up-left (tap)", "Tap UL"),
         ("Spin in place x4", "SpinInPlace x4"), ("ESS right x7", "ESS Rx7"),
         ("Tap Z, let camera settle", "FIN1"), ("Hold Up 5 frames, then A", "FIN2")]
if len(sys.argv) > 3:   # "Label=step;Label=step;..."
    STEPS = [tuple(p.split("=", 1)) for p in sys.argv[3].split(";")]
    STEPS += [("Hold Z (keep holding)", "FINZ1"), (f"Hold Up {UPN} frames, then A", "FINZ2")] if HOLDZ else \
             [("Tap Z, let camera settle", "FIN1"), (f"Hold Up {UPN} frames, then A", "FIN2")]
g = G(ROM)
fw = C.c_int.in_dll(g.gfx, "harness_w"); fh = C.c_int.in_dll(g.gfx, "harness_h")
buf = (C.c_ubyte * (1024 * 1024 * 4)).in_dll(g.gfx, "harness_frame")
W, H, PW = 640, 480, 330
def font(sz):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()
F, FB, FS = font(15), font(18), font(13)
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W + PW}x{H}",
                         "-r", "20", "-i", "-", "-pix_fmt", "yuv420p", "-vcodec", "libx264", "-crf", "20", out], stdin=subprocess.PIPE)
cur = [-1]; clip = [False]; n = [0]
orig = g.frame
def frame(b=0, x=0, y=0, k=1):
    for _ in range(k):
        orig(b, x, y)
        w, h = fw.value, fh.value
        img = Image.frombytes("RGBA", (w, h), bytes(buf[:w * h * 4])).convert("RGB").resize((W, H), Image.NEAREST)
        cv = Image.new("RGB", (W + PW, H), (18, 18, 24)); cv.paste(img, (0, 0)); d = ImageDraw.Draw(cv)
        px, py, pz, f = g.pos()
        if px < -1438 and pz > 430: clip[0] = True
        d.text((W + 14, 10), title, fill=(255, 255, 255), font=FB)
        for i, (lab, _) in enumerate(STEPS):
            yy = 44 + i * 26
            col = (255, 220, 90) if i == cur[0] else ((120, 200, 120) if i < cur[0] else (150, 150, 160))
            if i == cur[0]: d.rectangle([W + 6, yy - 3, W + PW - 6, yy + 21], fill=(60, 52, 20))
            d.text((W + 14, yy), f"{i + 1}. {lab}", fill=col, font=F)
        # watches
        y0 = 44 + len(STEPS) * 26 + 6
        d.line([W + 10, y0 - 4, W + PW - 10, y0 - 4], fill=(70, 70, 80))
        for j, t in enumerate((f"X  {px:.4f}", f"Y  {py:.4f}", f"Z  {pz:.4f}", f"Angle  {f:04X}", f"Camera  {g.cam():04X}")):
            d.text((W + 14, y0 + j * 19), t, fill=(200, 230, 255), font=FS)
        # input display: stick + buttons
        cx, cy, r = W + 250, y0 + 44, 36
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(150, 150, 160), width=2)
        sx, sy = cx + x * r / 80, cy - y * r / 80
        d.line([cx, cy, sx, sy], fill=(200, 200, 210), width=2); d.ellipse([sx - 6, sy - 6, sx + 6, sy + 6], fill=(240, 240, 240))
        d.text((cx - r, cy + r + 4), f"({x},{y})", fill=(170, 170, 180), font=FS)
        for j, (nm, m, c) in enumerate((("A", A, (70, 120, 255)), ("Z", Z, (200, 200, 200)), ("R", R, (200, 200, 200)))):
            bx, by = W + 160 + j * 0, y0 + 100 + 0
            bx = W + 150 + j * 32
            d.rounded_rectangle([bx, H - 30, bx + 26, H - 8], 5, fill=c if b & m else (45, 45, 55), outline=(120, 120, 130))
            d.text((bx + 8, H - 28), nm, fill=(0, 0, 0) if b & m else (150, 150, 160), font=FS)
        if clip[0]: d.text((W + 14, H - 30), "CLIP!", fill=(120, 255, 120), font=FB)
        proc.stdin.write(cv.tobytes()); n[0] += 1
g.frame = frame
g.load(LP); g.run([(20, 0, 0, 0)])
for i, (lab, a) in enumerate(STEPS):
    cur[0] = i
    if a == "FIN1": g.run([(1, Z, 0, 0), (1, 0, 0, 0)]); g.target_untarget_snap()
    elif a == "FIN2": g.run([(UPN, 0, 0, 80), (25, A, 0, 80), (40, 0, 0, 80)])
    elif a == "FINZ1": g.run([(6, Z, 0, 0)])
    elif a == "FINZ2": g.run([(UPN, Z, 0, 80), (25, Z | A, 0, 80), (40, 0, 0, 80)])
    else:
        step(g, a)
        if not a.startswith("Run "): g.run([(6, 0, 0, 0)])
proc.stdin.close(); proc.wait()
print(out, n[0], "frames,", "CLIP" if clip[0] else "NO CLIP")
