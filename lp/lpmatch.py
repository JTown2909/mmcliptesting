"""Match reachable exact states against the clip windows, one move back.
state (from lpstates_*.jsonl)  --[turn T1]--> facing a --[move M, from the displacement table]--> P'
--[turn T2]--> facing f;  candidate if P' lies in the window of (finish, bin(f), e).
Turns are exact arithmetic: none, ESS L/R x1..8 (+/-0x708 k), spin in place x1..4 (-0x1E0 n).
Writes candidates (full action lists) to lpmatch_candidates.txt for emulator verification."""
import json, glob, os, sys, numpy as np
SP = "/tmp/claude-0/s/946963249406/scratchpad"
# --- clip windows
W = {}
for fn in glob.glob(SP + "/lpwindows_*.jsonl"):
    for l in open(fn):
        r = json.loads(l)
        if r["rows"]: W[(r.get("finish", "tap"), r["bin"] >> 4, r["e"])] = np.array(r["rows"])
def inside(rows, x, z, tol=0.001):
    zs = rows[:, 0]
    ok = (z >= zs[0] - 0.025) & (z <= zs[-1] + 0.025)
    xl = np.interp(z, zs, rows[:, 1]); xr = np.interp(z, zs, rows[:, 2])
    return ok & (x >= xl - tol) & (x <= xr + tol)
# --- displacement table
D = {}
for fn in glob.glob(SP + "/lpdisp_*.jsonl"):
    for l in open(fn):
        r = json.loads(l)
        if r["ok"]: D[(r["a"] >> 4, r["move"])] = (r["dx"], r["dz"], r["fa"], r["move"])
MOVES = sorted({m for _, m in D})
KEEP = {"SidehopL", "SidehopR", "ScootFwd", "Backflip", "ZSpinU", "ZSpinL", "ZSpinR", "ScootL1", "ScootR1"}
# --- states
S = []
for fn in glob.glob(SP + "/lpstates_*.jsonl"):
    for l in open(fn): S.append(json.loads(l))
X = np.array([s["x"] for s in S]); Z = np.array([s["z"] for s in S]); F = np.array([s["f"] for s in S], dtype=np.int64)
TURNS = [("", 0)] + [(f"ESS Lx{k}", 0x708 * k) for k in range(1, 9)] + [(f"ESS Rx{k}", -0x708 * k) for k in range(1, 9)] \
        + [(f"SpinInPlace x{n}", -0x1E0 * n) for n in range(1, 5)]
print(f"windows {len(W)}, displacement entries {len(D)}, states {len(S)}", flush=True)
out = open(SP + "/lpmatch_candidates.txt", "w"); n = 0
def emit(idx, extra, info):
    global n
    for i in idx:
        acts = S[i]["path"] + [a for a in extra if a]
        out.write(json.dumps(dict(actions=acts, info=info, start=[S[i]["x"], S[i]["z"], S[i]["f"]])) + "\n"); n += 1
# zero moves: the state itself (plus a turn) is already in a window
for t2, d2 in TURNS:
    f = (F + d2) & 0xFFFF
    for (fin, b, e), rows in W.items():
        sel = np.nonzero(((f >> 4) == b) & inside(rows, X, Z))[0]
        emit(sel, [t2], f"{fin} bin {b*16:04X} e={e} no move")
# one move
for t1, d1 in TURNS:
    a = (F + d1) & 0xFFFF
    for m in MOVES:
        dx = np.full(len(S), np.nan); dz = np.full(len(S), np.nan); fa = a.copy()
        for i, ab in enumerate(a >> 4):
            v = D.get((int(ab), m))
            if v: dx[i], dz[i] = v[0], v[1]
            if v and m not in KEEP: fa[i] = v[2]
        X2, Z2 = X + dx, Z + dz
        for t2, d2 in TURNS:
            f = (fa + d2) & 0xFFFF
            for (fin, b, e), rows in W.items():
                sel = np.nonzero(((f >> 4) == b) & inside(rows, X2, Z2, tol=0.02) & ~np.isnan(X2))[0]
                emit(sel, [t1, m, t2], f"{fin} bin {b*16:04X} e={e} move {m}")
print("candidates", n)
