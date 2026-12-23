"""Footage of an observatory angle setup with steps, watches and input display beside the picture.
usage: obsvideo.py out.mp4 title route(3bomb|2bomb)"""
import sys, os, ctypes as C, subprocess
os.environ["M64_GFX"] = "video-angrylion-headless.so"; os.environ["M64_RSP"] = "mupen64plus-rsp-cxd4.so"
out, title, ROUTE = sys.argv[1], sys.argv[2], sys.argv[3]; sys.argv = ["x", "0", "1", "0"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import obsbfs3 as B
from PIL import Image, ImageDraw, ImageFont
ROUTES = {
 "v3": [("ESS down x1 (to 259B)", ("ess", -1)), ("Bomb: pull, set down, get hit", ("do", "Bomb")),
        ("ESS down x8 (to EADF)", ("ess", -8)), ("Bomb", ("do", "Bomb")),
        ("ESS up x1 (to EF6D)", ("ess", 1)), ("Bomb (camera settles at 4FD4)", ("do", "Bomb")),
        ("Put on Zora Mask (to CFD4)", ("mask", 0)), ("ESS right x8 (to 0814)", ("ess", 8)), ("Done: angle 0814", ("idle", 40))],
 "fp": [("Snap up (to camera, 2CAB)", ("snap", "U")), ("ESS up x5 (to 4FD3)", ("ess", 5)),
        ("C-up: first person", ("raw", [(1, B.U_CBUTTON, 0, 0), (20, 0, 0, 0)])),
        ("C-up: back out (camera 4FD4)", ("raw", [(1, B.U_CBUTTON, 0, 0), (10, 0, 0, 0)])),
        ("Put on Zora Mask (to CFD4)", ("mask", 0)), ("ESS up x8 (to 0814)", ("ess", 8)), ("Done: angle 0814, no damage", ("idle", 40))],
 "fpnomask": [("Snap up (to camera, 2CAB)", ("snap", "U")), ("ESS up x5 (to 4FD3)", ("ess", 5)),
        ("C-up: first person", ("raw", [(1, B.U_CBUTTON, 0, 0), (20, 0, 0, 0)])),
        ("C-up: back out (camera 4FD4)", ("raw", [(1, B.U_CBUTTON, 0, 0), (10, 0, 0, 0)])),
        ("Snap down (to CFD4)", ("snap", "D")), ("ESS up x8 (to 0814)", ("ess", 8)), ("Done: angle 0814, no mask/damage", ("idle", 40))],
 "shield": [("Pull a bomb (C-left)", ("raw", [(1, B.BOMBB, 0, 0), (25, 0, 0, 0)])),
            ("Set it down (A), wait 4 frames", ("raw", [(1, B.A, 0, 0), (4, 0, 0, 0)])),
            ("Hold R (shield) through the blast", ("raw", [(90, B.R, 0, 0), (20, 0, 0, 0)])),
            ("ESS up x4 (to 48C3)", ("ess", 4)),
            ("Pull a bomb, set it down", ("raw", [(1, B.BOMBB, 0, 0), (25, 0, 0, 0), (1, B.A, 0, 0), (4, 0, 0, 0)])),
            ("Hold R through the blast", ("raw", [(90, B.R, 0, 0), (20, 0, 0, 0)])),
            ("Done: no damage taken", ("idle", 40))],
 "hit1": [("ESS down x6 (to 0273)", ("ess", -6)),
          ("Shielded bomb", ("raw", [(1, B.BOMBB, 0, 0), (25, 0, 0, 0), (1, B.A, 0, 0), (4, 0, 0, 0), (90, B.R, 0, 0), (20, 0, 0, 0)])),
          ("ESS down x4 (to E653)", ("ess", -4)),
          ("Shielded bomb", ("raw", [(1, B.BOMBB, 0, 0), (25, 0, 0, 0), (1, B.A, 0, 0), (4, 0, 0, 0), (90, B.R, 0, 0), (20, 0, 0, 0)])),
          ("Press A", ("raw", [(1, B.A, 0, 0), (30, 0, 0, 0)])),
          ("GFS out, swing holding up", ("raw", [(1, B.GFSB, 0, 0), (40, 0, 0, 0), (1, B.GFSB, 0, 80), (6, 0, 0, 80), (40, 0, 0, 0)])),
          ("Put on Zora Mask", ("mask", 0)), ("ESS down x5 (to 0814)", ("ess", -5)), ("Done: angle 0814", ("idle", 40))],
 "3bomb": [("ESS down x4 (to 1083)", ("ess", -4)), ("Bomb: pull, set down, get hit", ("do", "Bomb")),
           ("ESS up x3 (to 231D)", ("ess", 3)), ("Bomb", ("do", "Bomb")),
           ("ESS down x3 (to 0B88)", ("ess", -3)), ("Bomb", ("do", "Bomb")),
           ("Put on Zora Mask (faces camera)", ("mask", 0)), ("ESS right x8 (to 0814)", ("ess", 8)), ("Done: angle 0814", ("idle", 40))],
 "2bomb": [("Bomb: pull, set down, get hit", ("do", "Bomb")),
           ("GFS out, swing holding up-right", ("do", "GSwing UR")),
           ("ESS down x2 (to 11F0)", ("ess", -2)), ("Bomb", ("do", "Bomb")),
           ("Put on Zora Mask (faces camera)", ("mask", 0)), ("ESS right x8 (to 0814)", ("ess", 8)), ("Done: angle 0814", ("idle", 40))]}
STEPS = ROUTES[ROUTE]
g = B.G(B.ROM)
fw = C.c_int.in_dll(g.gfx, "harness_w"); fh = C.c_int.in_dll(g.gfx, "harness_h")
buf = (C.c_ubyte * (1024 * 1024 * 4)).in_dll(g.gfx, "harness_frame")
W, H, PW = 640, 480, 330
def font(sz):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p, sz) if os.path.exists(p) else ImageFont.load_default()
F, FB, FS = font(15), font(18), font(13)
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W + PW}x{H}",
                         "-r", "20", "-i", "-", "-pix_fmt", "yuv420p", "-vcodec", "libx264", "-crf", "20", out], stdin=subprocess.PIPE)
cur = [-1]; n = [0]; orig = g.frame
BTN = (("A", B.A, (70, 120, 255)), ("B", B.B, (60, 200, 90)), ("Z", B.Z, (200, 200, 200)),
       ("C<", B.BOMBB, (240, 200, 40)), ("Cv", B.GFSB, (240, 200, 40)), ("C>", B.R_CBUTTON, (240, 200, 40)), ("C^", B.U_CBUTTON, (240, 200, 40)), ("R", B.R, (230, 120, 200)))
def frame(b=0, x=0, y=0, k=1):
    for _ in range(k):
        orig(b, x, y)
        w, h = fw.value, fh.value
        img = Image.frombytes("RGBA", (w, h), bytes(buf[:w * h * 4])).convert("RGB").resize((W, H), Image.NEAREST)
        cv = Image.new("RGB", (W + PW, H), (18, 18, 24)); cv.paste(img, (0, 0)); d = ImageDraw.Draw(cv)
        px, py, pz, f = g.pos()
        d.text((W + 14, 10), title, fill=(255, 255, 255), font=FB)
        for i, (lab, _) in enumerate(STEPS):
            yy = 42 + i * 25
            col = (255, 220, 90) if i == cur[0] else ((120, 200, 120) if i < cur[0] else (150, 150, 160))
            if i == cur[0]: d.rectangle([W + 6, yy - 3, W + PW - 6, yy + 20], fill=(60, 52, 20))
            d.text((W + 14, yy), f"{i + 1}. {lab}", fill=col, font=F)
        y0 = 42 + len(STEPS) * 25 + 6
        d.line([W + 10, y0 - 4, W + PW - 10, y0 - 4], fill=(70, 70, 80))
        for j, t in enumerate((f"X  {px:.3f}", f"Y  {py:.3f}", f"Z  {pz:.3f}", f"Angle  {f:04X}", f"Camera  {g.cam():04X}",
                               f"Health  {B.health(g) / 16:.1f} hearts")):
            d.text((W + 14, y0 + j * 18), t, fill=(255, 255, 140) if t.startswith("Angle") else (200, 230, 255), font=FS)
        cx, cy, r = W + 260, y0 + 50, 34
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(150, 150, 160), width=2)
        sx, sy = cx + x * r / 80, cy - y * r / 80
        d.line([cx, cy, sx, sy], fill=(200, 200, 210), width=2); d.ellipse([sx - 6, sy - 6, sx + 6, sy + 6], fill=(240, 240, 240))
        d.text((cx - r, cy + r + 4), f"({x},{y})", fill=(170, 170, 180), font=FS)
        for j, (nm, m, c) in enumerate(BTN):
            bx = W + 14 + j * 40
            d.rounded_rectangle([bx, H - 30, bx + 34, H - 8], 5, fill=c if b & m else (45, 45, 55), outline=(120, 120, 130))
            d.text((bx + 8, H - 28), nm, fill=(0, 0, 0) if b & m else (150, 150, 160), font=FS)
        proc.stdin.write(cv.tobytes()); n[0] += 1
if ROUTE.startswith("fp"):              # Tatl's one-time room message used up off camera (the user's run has none)
    import obsfp; obsfp.root(g)
    if ROUTE == "fpnomask": g.write(0x801EF4AC + 3, bytes([0x56]))   # the save's own C-right item back: no Zora Mask
    g.frame = frame; g.run([(20, 0, 0, 0)])
else:
    g.frame = frame
    B.setup(g); g.write(0x801EF4AC + 3, bytes([0x50])); g.run([(20, 0, 0, 0)])   # Zora Mask on C-right
for i, (lab, (kind, v)) in enumerate(STEPS):
    cur[0] = i
    if kind == "ess":
        if B.ess_turn(g, v) is None: print("ESS failed:", lab, "%04X cam %04X" % (B.yaw(g), g.cam()))
    elif kind == "do": B.do(g, v)
    elif kind == "raw": g.run(v)
    elif kind == "mask": g.run([(2, B.R_CBUTTON, 0, 0), (140, 0, 0, 0)])
    elif kind == "snap": g.run([(30, 0, *B.ESSD[v]), (4, 0, 0, 0)])
    else: g.run([(v, 0, 0, 0)])
    B.settle(g)
proc.stdin.close(); proc.wait()
print(out, n[0], "frames, final angle %04X" % B.yaw(g), "OK" if B.yaw(g) == 0x0814 else "MISS", "health %02X" % B.health(g))
