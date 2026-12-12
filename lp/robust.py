"""Does a setup still clip if the player waits a different number of frames between steps?"""
import sys, random; sys.path.insert(0, ".")
from lpsteps import *
P = sys.argv[1].split(" | "); fin, e = sys.argv[2], int(sys.argv[3])
g = G(ROM)
def trial(gaps):
    g.load(LP); g.run([(2, 0, 0, 0)])
    for a, w in zip(P, gaps):
        step(g, a)
        if w and not a.startswith("Run "): g.run([(w, 0, 0, 0)])
    return (final_z if fin == "holdz" else final)(g, e)
for w in (0, 5, 15, 30, 60):
    print("all gaps", w, "CLIP" if trial([w] * len(P)) else "no", flush=True)
random.seed(1); ok = 0
for t in range(20): ok += trial([random.randint(0, 40) for _ in P])
print("random gaps 0-40:", ok, "/ 20")
