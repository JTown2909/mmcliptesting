"""Map the clip window (sliver) for each 16-angle facing bin and walk length e (Up held 4+e frames).
For each z row: coarse x scan around the predicted line, then bisect both edges to 0.0025.
Output: JSON lines {bin, e, rows: [[z, x_left, x_right], ...]} in lpwindows_<part>.jsonl"""
import sys, os, json, math; sys.path.insert(0, ".")
from lpfinal import *
def strip(f, e):
    """rough clip rest point for facing f (from the coarse scan); e = extra Up frames"""
    t = (f - 0x0240)
    x = -1434.913 - t * (2.635 / 0x200); z = 380.594 + t * (0.258 / 0x200)
    a = (f + 0xD7) / 65536 * 2 * math.pi
    return x - 9 * e * math.sin(a), z - 9 * e * math.cos(a)
part, nparts = int(sys.argv[1]), int(sys.argv[2])
g = G(ROM); g.load(LP); g.run([(2, 0, 0, 0)]); g.save(f"/dev/shm/_lpf0.m64")
FIN = os.environ.get("FINISH", "tap")
FINAL = final_z if FIN == "holdz" else final
out = open(SP + f"/lpwindows_{FIN}_{part}.jsonl", "a")
def clips(x, z, f, e):
    place(g, x, z, f); return FINAL(g, e)
def edge(xin, xout, z, f, e):
    for _ in range(4):
        m = (xin + xout) / 2
        if clips(m, z, f, e): xin = m
        else: xout = m
    return xin
jobs = [(b, e) for b in range(0x230, 0x460, 0x10) for e in (0, 1, 2)]
def row(z, xc, f, e, half=0.1, step=0.005):
    """edges of the clip window on row z, searching around xc; None if no clip on this row"""
    hits = [x for x in [xc + i * step for i in range(-int(half / step), int(half / step) + 1)] if clips(x, z, f, e)]
    if not hits: return None
    return [round(z, 4), edge(min(hits), min(hits) - step, z, f, e), edge(max(hits), max(hits) + step, z, f, e)]
for b, e in jobs[part::nparts]:
    xs0, zs0 = strip(b, e)
    if FIN == "holdz": xs0 += 0.17          # hold-Z windows sit ~0.17 east of the tap-target ones (sheet 0x400)
    seed = None
    for dz in (0, 0.15, -0.15, 0.3, -0.3, 0.45):
        r = row(zs0 + dz, xs0, b, e, half=0.2)
        if r: seed = r; break
    rows = []
    if seed:
        rows = [seed]
        for direction in (1, -1):          # trace up and down from the seed row
            z, xc = seed[0], (seed[1] + seed[2]) / 2
            while True:
                z += 0.05 * direction
                r = row(z, xc, b, e, half=0.04)
                if not r: break
                rows.append(r); xc = (r[1] + r[2]) / 2
        rows.sort()
    out.write(json.dumps(dict(bin=b, e=e, finish=FIN, rows=rows)) + "\n"); out.flush()
    print(f"bin {b:04X} e={e}: {len(rows)} rows" + (f", z {rows[0][0]}..{rows[-1][0]}, x {min(r[1] for r in rows):.4f}..{max(r[2] for r in rows):.4f}" if rows else ""), flush=True)
