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
out = open(SP + f"/lpwindows_{part}.jsonl", "a")
def clips(x, z, f, e):
    place(g, x, z, f); return final(g, e)
def edge(xin, xout, z, f, e):
    for _ in range(4):
        m = (xin + xout) / 2
        if clips(m, z, f, e): xin = m
        else: xout = m
    return xin
jobs = [(b, e) for b in range(0x230, 0x460, 0x10) for e in (0, 1, 2)]
for b, e in jobs[part::nparts]:
    xs0, zs0 = strip(b, e)
    rows, seen, empty = [], False, 0
    z = zs0 - 0.8
    xc, span = xs0, 0.5
    while z < zs0 + 1.2:
        hits = [x for x in [xc + i * 0.01 for i in range(-int(span / 0.01), int(span / 0.01) + 1)] if clips(x, z, b, e)]
        if hits:
            l = edge(min(hits), min(hits) - 0.01, z, b, e); r = edge(max(hits), max(hits) + 0.01, z, b, e)
            rows.append([round(z, 4), l, r]); seen = True; empty = 0
            xc, span = (l + r) / 2, 0.08
        elif seen:
            empty += 1
            if empty >= 3: break
        z += 0.05
    out.write(json.dumps(dict(bin=b, e=e, rows=rows)) + "\n"); out.flush()
    print(f"bin {b:04X} e={e}: {len(rows)} rows" + (f", z {rows[0][0]}..{rows[-1][0]}, x {rows[0][1]:.4f}..{rows[-1][2]:.4f}" if rows else ""), flush=True)
