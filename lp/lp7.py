"""lp7: lp6 plus a first-person step ("FP": C-up in, C-up out). Leaving first person puts the camera right behind
Link, so the snaps that follow land on new angles (off the camera/ESS grid lp6 could reach) - the trick that solved
the damage-free observatory 0814 setup. Only paths that use FP are checked (lp6 covers the rest); FP is tried first.
Counts as a step. Rules as lp6 (NODIAG=1 NOPINS=1: no diagonals, no pins).

lp6: 6-step setups. Every path of up to 4 emulated steps (one timed cardinal run + shield allowed, at most once),
then: (a) a turn into clip-ready facing + a final move, (b) a move landing exactly in a clip spot + one turn,
(c) an exact clip-spot position + two turns, (d) a final move (5-step paths whose 4th step is a move).
Derived from lp5.
(Derived from lp4.) Exhaustive <=4-step search for the laundry clip spot, every known move (emulated).
Steps: snaps, specific ESS L/R 1..8, spins 1..4, tap turns (8), scoots, sidehops, backflip, Z-spins, wall pins,
and (mode RUNS) one timed run into shield. Every node: position check vs all slivers (any facing) and, if the
facing also fits, the real finish. Last step: the move table (measured ending at the clip spot) predicts each
final move's landing; only predicted near-hits are emulated.
usage: lp4.py part nparts [RUNS]"""
import sys, os, json, glob; sys.path.insert(0, ".")
from lpsteps import *
part, nparts = int(sys.argv[1]), int(sys.argv[2]); RUNS = len(sys.argv) > 3
# NODIAG=1: diagonal stick inputs are banned (taps and timed runs only in the 4 cardinal directions)
DIRS = ["U", "L", "D", "R"] if os.environ.get("NODIAG") else list(H8)
TURNS = ["SnapU", "SnapD", "SnapL", "SnapR"] + [f"ESS {s}x{k}" for s in "LR" for k in range(1, 9)] \
      + [f"SpinInPlace x{n}" for n in range(1, 5)] + [f"Tap {d}" for d in DIRS]
MOVES = ["ScootFwd", "ScootL1", "ScootR1", "SidehopL", "SidehopR", "Backflip", "ZSpinU", "ZSpinL", "ZSpinR"]
PINS = [f"Pin {d}" for d in H8]
# Pins dropped: with Z held Link keeps strafing, so a "pin" is really an exact-length hold (Pin L needed exactly 150 frames)
STEPS = ["FP"] + TURNS + MOVES + ([] if os.environ.get("NOPINS") else PINS)
START = int(os.environ.get("START", 0))   # resume: skip first steps with a lower index (and the root node)
# RESUME=<previous .out file>: skip depth-1/2 prefixes it reports done (finer-grained than START)
DONE1, DONE2 = set(), set()
if os.environ.get("RESUME"):
    import ast
    for l in open(os.environ["RESUME"]):
        t = l.strip()
        if t.startswith("done ["):
            p = tuple(ast.literal_eval(t[5:t.index("]") + 1]))
            (DONE1 if len(p) == 1 else DONE2).add(p)
PARTIAL1 = {p[:1] for p in DONE2} - DONE1
SKIPROOT = bool(DONE1 or DONE2)   # root node already done
D = {}
for fn in glob.glob(SP + "/lpdisp_*.jsonl"):
    for l in open(fn):
        r = json.loads(l)
        if r["ok"]: D[(r["a"] >> 4, r["move"])] = (r["dx"], r["dz"])
g = G(ROM); g.load(LP); g.run([(2, 0, 0, 0)]); pid = os.getpid(); base0 = f"/dev/shm/_q{pid}_base.m64"; g.save(base0)
stk = [f"/dev/shm/_q{pid}_{i}.m64" for i in range(12)]
out = open(SP + f"/lp7{'N' if os.environ.get('NODIAG') else ''}{'R' if RUNS else ''}_{part}.txt", "a")
seen = {}; nodes = [0]; tried = set()
def kind(a): return a.split()[0] if not a.startswith("ESS") else "ESS"
def allowed(prev, a):
    if prev is None: return True
    if kind(prev) in ("ESS", "SpinInPlace") and kind(a) == kind(prev): return False
    if prev.startswith("Snap") and a.startswith("Snap"): return False
    if prev == "FP" and a == "FP": return False
    return True
def nsteps(path): return len([p for p in path if p != "Shield"])
def report(path, d):
    """Link stands at a node: position hit? full clip with the current facing? (verified by a clean replay)"""
    x, y, z, f = g.pos()
    if pos_dist(x, z) > 0.02: return
    g.save(stk[7]); g.load(base0)
    for a in path: step(g, a)
    x, y, z, f = g.pos(); pd = pos_dist(x, z)
    if pd > 0.02:
        out.write(f"unverified {' | '.join(path)}\n"); out.flush(); g.load(stk[7]); return
    tag = f"POS steps={nsteps(path)} {' | '.join(path)}  (rest {x:.4f},{z:.4f} facing {f:04X} dist {pd:.4f})"
    full = []
    for fin, e, rows in WB.get(f >> 4, ()):
        if sliver_dist(rows, x, z) <= 0.02:
            g.save(stk[3] + "f"); ok = (final_z if fin == "holdz" else final)(g, e); g.load(stk[3] + "f")
            if ok: full.append(f"{'hold Z' if fin == 'holdz' else 'tap target'} Up {4 + e}")
    msg = ("CLIP " + tag + " -> " + ", ".join(full)) if full else tag
    out.write(msg + "\n"); out.flush(); print(msg, flush=True); g.load(stk[7])
def last_move(path, d):
    """predict every final move from here with the clip-spot move table; emulate predicted near-hits"""
    x, y, z, f = g.pos()
    if nsteps(path) >= 6: return
    for m in MOVES:
        v = D.get((f >> 4, m))
        if not v or (path and not allowed(path[-1], m)): continue
        if pos_dist(x + v[0], z + v[1]) > 0.3: continue
        k = (round(x, 4), round(z, 4), f, g.cam(), m)
        if k in tried: continue
        tried.add(k); g.save(stk[6]); step(g, m); report(path + [m], d + 1); g.load(stk[6])
def turn_then_move(path, d):
    """path has 3 steps: try every turn as step 4; if Link then faces a clip-ready angle, try final moves"""
    x, y, z, f0 = g.pos()
    # facing bins (clip-ready range) from which some final move would land near a clip spot
    good = {b for b in range(0x22, 0x47) for m in MOVES
            if (b, m) in D and pos_dist(x + D[(b, m)][0], z + D[(b, m)][1]) <= 0.3}
    if not good: return
    g.save(stk[8])
    for t in TURNS:
        if path and not allowed(path[-1], t): continue
        k = t.split()
        if k[0] == "ESS": pf = (f0 + (0x708 if k[1][0] == "L" else -0x708) * int(k[1][2:])) & 0xFFFF
        elif k[0] == "SpinInPlace": pf = (f0 - 0x1E0 * int(k[1][1:])) & 0xFFFF
        else: pf = None
        if pf is not None and not any(abs((pf >> 4) - b) <= 1 for b in good): continue
        g.load(stk[8]); step(g, t)
        if (g.pos()[3] >> 4) in good: last_move(path + [t], d + 1)
    g.load(stk[8])
def turns_then_report(path, d, nmax, slot):
    """Link stands exactly in a clip spot: try 1..nmax cheap/ESS turns and the finish (report checks facing)"""
    g.save(stk[slot])
    for t in TURNS:
        if path and not allowed(path[-1], t): continue
        g.load(stk[slot]); step(g, t); report(path + [t], d + 1)
        if nmax > 1: turns_then_report(path + [t], d + 1, nmax - 1, slot + 1); g.load(stk[slot])
    g.load(stk[slot])
def move_then_turn(path, d):
    """(b): a move predicted to land within reach of a clip spot, then one turn"""
    x, y, z, f = g.pos()
    g.save(stk[9])
    for m in MOVES:
        v = D.get((f >> 4, m))
        if not v or (path and not allowed(path[-1], m)): continue
        if pos_dist(x + v[0], z + v[1]) > 0.3: continue
        k = (round(x, 4), round(z, 4), f, g.cam(), m, "mt")
        if k in tried: continue
        tried.add(k); g.load(stk[9]); step(g, m); x2, y2, z2, f2 = g.pos()
        if pos_dist(x2, z2) <= 0.02: turns_then_report(path + [m], d + 1, 1, 10)
    g.load(stk[9])
def runs(path, d):
    """one timed run (8 dirs, 1..30 frames) then shield"""
    g.save(stk[5])
    for dn in DIRS:
        for n in range(1, 31):
            g.load(stk[5]); step(g, f"Run {dn} {n}"); step(g, "Shield")
            p2 = path + [f"Run {dn} {n}", "Shield"]
            report(p2, d + 1)
            last_move(p2, d + 1)
            if nsteps(p2) == 4:
                for fn_ in (turn_then_move, move_then_turn):
                    g.load(stk[5]); step(g, f"Run {dn} {n}"); step(g, "Shield"); fn_(p2, d + 1)
    g.load(stk[5])
def dfs(path, d, prev):
    g.save(stk[d]); nodes[0] += 1
    if (d == 1 and tuple(path) in DONE1) or (d == 2 and tuple(path) in DONE2): return
    resumed = d == 1 and tuple(path) in PARTIAL1   # node work for this first step was done before the restart
    if (d == 0 and (START or SKIPROOT)) or resumed or "FP" not in path: pass   # paths without FP: lp6's job
    else:
        report(path, d)
        last_move(path, d)
        if nsteps(path) == 4:
            turn_then_move(path, d); g.load(stk[d])
            move_then_turn(path, d); g.load(stk[d])
            x, y, z, f = g.pos()
            if pos_dist(x, z) <= 0.02: turns_then_report(path, d, 2, 10); g.load(stk[d])
    if (d == 0 and (START or SKIPROOT)) or resumed or "FP" not in path: pass
    elif RUNS and d <= 2 and not any(p.startswith("Run") for p in path): runs(path, d); g.load(stk[d])   # timed runs only in the first 3 steps
    if d >= 4: return
    for a in STEPS:
        if not allowed(prev, a): continue
        if d == 0 and (STEPS.index(a) % nparts != part or STEPS.index(a) < START): continue
        g.load(stk[d])
        if step(g, a) is False: continue          # FP that did not enter/leave first person
        x, y, z, f = g.pos(); k = (round(x, 4), round(z, 4), f, g.cam())
        if seen.get(k, 9) <= d + 1: continue
        seen[k] = d + 1
        dfs(path + [a], d + 1, a)
    if d == 1: print(f"  done {path} nodes {nodes[0]}", flush=True)
    if d == 2: print(f"    done {path} nodes {nodes[0]}", flush=True)
dfs([], 0, None)
print("finished nodes", nodes[0], flush=True)
