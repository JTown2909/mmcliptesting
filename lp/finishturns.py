"""From a core path, try sequences of up to 3 cheap turns (snap / tap / spin-in-place, no specific ESS) and the finish."""
import sys, os, itertools; sys.path.insert(0, ".")
from lpsteps import *
P = sys.argv[1].split(" | ")
CHEAP = ["SnapU", "SnapD", "SnapL", "SnapR"] + [f"Tap {d}" for d in (["U", "L", "D", "R"] if os.environ.get("NODIAG") else H8)] + [f"SpinInPlace x{n}" for n in range(1, 5)]
if os.environ.get("WITHESS"): CHEAP += [f"ESS {s}x{k}" for s in "LR" for k in range(1, 9)]
CORE, CORE2 = f"/dev/shm/_core_{os.getpid()}.m64", f"/dev/shm/_core2_{os.getpid()}.m64"
g = G(ROM); g.load(LP); g.run([(2, 0, 0, 0)])
for a in P: step(g, a)
x, y, z, f = g.pos(); print(f"core rest ({x:.4f},{z:.4f}) facing {f:04X}", flush=True)
g.save(CORE); found = 0
def ok_seq(seq):
    for i in range(1, len(seq)):
        a, b = seq[i - 1], seq[i]
        if a.split()[0] == b.split()[0] and not a.startswith("Snap") and not a.startswith("Tap"): return False   # no ESS-ESS / spin-spin
        if a.startswith("Snap") and b.startswith("Snap"): return False
    return True
for L in [int(v) for v in os.environ.get("LENS", "1,2,3").split(",")]:
    for seq in itertools.product(CHEAP, repeat=L):
        if not ok_seq(seq): continue
        g.load(CORE)
        for a in seq: step(g, a)
        x, y, z, f = g.pos()
        if not (0x0220 <= f <= 0x0460): continue
        g.save(CORE2)
        for fin in ("tap", "holdz"):
            for e in (0, 1, 2):
                g.load(CORE2)
                if (final_z if fin == "holdz" else final)(g, e):
                    g.load(LP); g.run([(2, 0, 0, 0)])                 # confirm with a clean replay from the entry
                    for a in P + list(seq): step(g, a)
                    if not (final_z if fin == "holdz" else final)(g, e):
                        print("unverified", " | ".join(P + list(seq)), fin, e, flush=True); continue
                    found += 1
                    print(f"CLIP {' | '.join(P + list(seq))} | {'hold Z' if fin == 'holdz' else 'tap target'} | Up {4 + e} + A  facing {f:04X}", flush=True)
    print("done length", L, "found", found, flush=True)
