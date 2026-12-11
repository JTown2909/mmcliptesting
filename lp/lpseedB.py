"""Seeds with exactly one timed hold: prefix (ESS snap / target / depth<=1 counter step) | Run dir n | Shield or Stop.
usage: lpseedB.py part nparts  -> seedsB_<part>.jsonl"""
import sys, os, json; sys.path.insert(0, ".")
from lpsteps import *
part, nparts = int(sys.argv[1]), int(sys.argv[2])
pref = [["SnapR", "T"], ["T"], [], ["SnapL", "T"], ["SnapD", "T"], ["SnapR"], ["SnapL"], ["SnapD"]]
pref += [json.loads(l)["path"] for l in open(SP + "/seedsA.jsonl") if len(json.loads(l)["path"]) == 1]
g = G(ROM); g.load(LP); g.run([(2, 0, 0, 0)]); pid = os.getpid(); base = f"/dev/shm/_s{pid}.m64"; g.save(base)
out = open(SP + f"/seedsB_{part}.jsonl", "w")
for p in pref[part::nparts]:
    for d, (sx, sy) in H8.items():
        g.load(base)
        for a in p: step(g, a)
        for n in range(1, 31):
            g.frame(0, sx, sy); g.save(base + ".r")
            for end in ("Shield", "Stop"):
                g.load(base + ".r"); step(g, end); x, y, z, f = g.pos()
                out.write(json.dumps(dict(path=p + [f"Run {d} {n}", end], x=x, z=z, f=f)) + "\n")
            g.load(base + ".r")
    out.flush(); print("done prefix", p, flush=True)
