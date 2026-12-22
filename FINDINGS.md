# Laundry Pool / Counter clip research – status

All numbers are for JP 1.0, Deku Link, read from mupen64plus running the kz-lite
ROM with the user's kz states (see `emu/`).

## Laundry Pool clip

* Corner: north alley wall `z = 435` (x ≥ -1431, faces -z) meets the diagonal wall
  `(-1431,435) → (-1653,341)` (faces (0.39,-0.92)).  Behind the vertex is the
  wall `x = -1431` (z ≥ 435) that faces **-x**.
* MM's wall code does two passes (walls facing z, then walls facing x) and pushes Link
  even when he is up to his wall radius (14) *behind* a plane.  If one movement step
  lands Link (before collision) inside a tiny triangle at the vertex, the back wall
  `x = -1431` pushes him 14 units to x = -1445 – behind both front walls.
* Landing target (pre-collision position on the clip frame), measured by teleport:
  `x ∈ [-1431.00, -1431.00 + 0.12·(z − 434.05)]`, `z ∈ [434.05, 435.0]`
  (≈ 0.1 × 1 unit).  The spin's 2nd/3rd frame (step ≈ 13–15) is what reaches it.
* Reproduced the video's clip exactly: spin frame state
  `x=C4B313CE y=C117662B z=43D1BA1E`, shape 9754, movement yaw 0x474 → next frame
  `x=-1445.0 z=434.24` (matches `C4B4A000 … 43D91F59` in the video).
  Movement yaw window at that position: 0x470–0x480; position window ≈ 0.1 unit.
* Setup replay from room entry matches the video bit-for-bit up to C4B538B4
  (ESS right to 706E, Z, wait, left 10 frames, right 15 frames).  The stop at
  C4B3A704 was not reproduced (Link keeps decelerating to C4B38660 instead).

## Counter clip (Treasure Chest Shop)

* Corner: pillar front `z = 840` (x ≤ -240, faces -z) meets the counter's left
  diagonal `(-240,840) → (-175,811)`.  Behind: pillar east face `x = -240` (faces +x).
* Landing target by teleport: `x = -240.00` (window < 0.01), `z ∈ [839.1, 839.6]`.
  Room is axis aligned and the camera starts at yaw 0, so straight +z runs keep x exact.

## Searches run (no new clip found yet)

* Hold one notch from entry (± Z reset), A on frames 1–70: 0 real clips.
* 130 deterministic anchors (ESS turns to notches + Z resets, depth 3) × 8 notches,
  A on every distinct frame within 40 units of the corner at speed ≥ 5
  (763 spin attempts): 0 clips.

## Counter clip: exhaustive search with an exact simulator (cmg/)

* Imbued's setup (https://github.com/imbued/Chest-Minigame-Deku-Clip) replays bit-exactly in the
  emulator (`cmg/replay_imbued.py`) and clips.
* `cmg/sim.py` reproduces Deku movement in fp32 bit-exactly (`pos += (speed*Math_SinS(a))*1.5`,
  sine table read from RAM). Camera/cardinal tables for all 4096 facing bins measured in the
  emulator (`gen_cam.py`), exact targeted camera near the clip approach (`gen_camexact.py`).
  Clip oracle = exodus's grids + imbued's camera-creep model (`clipcheck.py`).
* New exact reset: hold Z + the notch into the SE corner until Link stops, release the stick, then
  Z: Link is at exactly (66, 134) with his facing unchanged, independent of hold length.
  Z + Down from a facing of exactly 0 pins z = 134 with x unchanged.
* Search results (BFS over (turn, move) pairs from the entry; turns = ESS ±1..8, cardinal
  L/R/D, cardinal+ESS, spin-in-place; moves = hold sidehop L/R, shield scoot forward, hold
  backflip, SE-corner pin, back-to-wall pin; final turn any of the above):
  * up to 3 pairs, all turns, with and without pins: 0 setups (~15M distinct end states each)
  * up to 5 pairs, ESS ≤ 4 taps, no cardinal mid-setup, with pins: 0 setups
  * 4 pairs, ESS ≤ 8, no cardinal mid-setup, with pins: exactly 2 setups, both imbued's
    (the video order and the alternate order).
  So within these moves imbued's setup is the shortest; a faster one needs a cardinal turn
  mid-setup (4-pair space with cardinals is ~4.5e9 states, not yet searched) or other move types
  (hold deku spins, guano scoots, untargeted runs).

### Extended moves (directional deku spins, cardinal/diagonal tap turns) — 4-pair search
* The room has two camera regions split near x = -430; spins/taps behave differently in each.
  Tables were measured in the east region (where the entry and clip are) and the search is
  restricted to x > -420.
* Exhaustive 4-pair search (171 turns × 18 moves per pair) → 3116 exact setups; the top 131 were
  replayed in the emulator, 87 clip. imbued's setup is among them. Best: see cmg/COUNTER_SETUPS.md.
* Directional spins: stick must go in on A's frame (or ≤1 frame after); shield timing irrelevant.
  Tap turns must be exactly 1 frame (as with imbued's cardinal turn).

## Laundry Pool: new searches (lp/)
* Current setup (user): ESS to 706E | target | release + run left (pause-buffered) | run right |
  shield | align to 4000 | 2 spins in place + ESS to 0400 | tap target | Up 4 frames + A = 9 steps.
  Placing Link at its end point (C4B3A704, 43BE5D01) facing 0400 and doing the finish reproduces
  the clip exactly (`lp/lpfinal.py`).
* Only facings 0240–0440 clip with the finish (Up 4 frames); each facing has its own rest point on
  a short line (x ≈ -1434.91 at 0240 … -1437.55 at 0440, z ≈ 380.6–380.9), window ≈ 0.05 wide.
* The corridor (~80 wide, sloped) makes the camera position-dependent, so flat-floor tables do not
  apply; searches run fully in the emulator.
* Holding Z+Up into the clip corner pins Link at a facing-dependent exact point (~(-1431.0, 420.3)
  for facings F700–FB80); no spin from there clips.
* Search 1 (`lpsearch.py`): entry or target | run d1 n1 | [run d2 n2] | shield | [tap] | finish:
  no clip.
* Search 2 (`lpdfs.py`, counter move set, no runs): every sequence of ≤ 3 steps from
  {ESS ±1..8, tap ×8, spin in place, sidehops, scoot, backflip, targeted spins U/L/R, earliest
  sideways scoots, wall pins ×8} (~15k distinct states), each state near the clip line tried with
  ≤ 2 extra turns + finish (Up 4–6 frames): no clip.

## Laundry Pool: exact clip windows + backward search (Dec 11)

- Exact clip windows mapped in the emulator for facing groups 0x230–0x450 (16 angles each share one sliver),
  Up held 4/5/6 frames (e=0/1/2), for both finishes:
  - tap-target finish: `lp/data/windows_tap.jsonl` (matches the "position range" sheet; e=2 never clips)
  - hold-Z finish: `lp/data/windows_holdz.jsonl` (matches the "0x0400 (hold z)" sheet; ~0.17 east; 100/105 bins clip incl. e=2)
  - Rows are `[z, x_left, x_right]`; slivers are only ~0.03–0.05 wide in x.
- Backward search (`lpmatch.py`): all 14.6k states reachable in ≤3 counter-style steps (incl. wall pins),
  × optional turn × one move (sidehop/scoot/backflip/Z-spin) × optional turn, against both finishes: **0 candidates**.
  Nearest reachable state is ~5 units from the clip point.
- Runs + shield + one cheap turn (`lpsearch2.py`) re-run against the exact windows, all 8 directions incl.
  diagonals, prefixes SnapR+T / T / none / SnapL+T / SnapD+T: **0 clips**.
- Conclusion: coarse moves can't hit a 0.03-wide sliver; the fine positioning in the current setup
  (run L → run R → shield) is doing work none of the modeled cheap moves can replace.

## Laundry Pool: first run-free clip (emulated beam search, Dec 11)

From the savestate entry (-1471.215, 378.778, facing B059, cam B06E), no timed holds:
ESS Lx7 | Backflip | ScootL1 | ESS Lx8 | ScootR1 | Tap UL | SpinInPlace x4 | ESS Rx7 (facing 0271)
| tap target, settle | Up 5 frames then A (holding Up). Rest (-1436.0475, 371.8007); ~0.0014 inside the sliver edge.
Only Up 5 clips; hold-Z finish does not. Depends on entering with facing B059 (no snap); user confirmed the entry is always identical. Footage: videos/laundry_runfree_setup.mp4. Replay: `lp/replay_hit.py`.

### Cheaper run-free setup (12 ESS taps), robust to waits between steps
ESS Lx6 | Backflip | ScootFwd | ESS Lx1 | ScootFwd | Tap U | Tap L | ESS Lx1 | SpinInPlace x4 | ESS Rx4
| tap target, settle | Up 5 + A. Rest (-1437.3087, 371.9004) facing 0355. Clips with 0/5/15/30/60-frame
waits between every step and 20/20 random waits (0–40). Footage: videos/laundry_runfree_12ess.mp4.
Also found (22 ESS, hold-Z finish): Tap DL | ESS Rx6 | Backflip | ESS Lx8 | ScootFwd | Tap R | Tap DL |
SpinInPlace x2 | ESS Rx8 | hold Z, Up 6 + A.
Next: lpbeam2.py adds ESS snaps (cheap) and an ESS-tap budget.

### Best so far: 2 specific-ESS steps (snaps free), robust to step timing
SnapD | ESS Rx2 | SidehopL | SpinInPlace x3 | ScootFwd | Tap DR | Tap UL | SpinInPlace x3 | ESS Lx6
| hold Z (keep holding) | Up 6 frames, then A. Clips with 0/5/15/30/60-frame waits and 20/20 random waits.
Footage: videos/laundry_2ess_steps.mp4. (Cost metric per user: number of steps needing a specific ESS turn.)

### Best so far: 1 specific-ESS step (everything else snaps / tap turns / spins / scoots), robust to step timing
SnapD | ESS Rx2 | SidehopL | SpinInPlace x2 | ScootFwd | Tap UR | Tap UL | SnapD | Tap DL (facing 02CA)
| hold Z (keep holding) | Up 6 frames, then A. Rest (-1437.1680, 362.8083).
Clips with 0/5/15/30/60-frame waits between every step and 20/20 random 0–40 waits.
Footage: videos/laundry_1ess_step.mp4. Found by lpbeam2.py (ESS budget 1).
Alternative 1-ESS setup (also robust, 0/5/15/30/60 + 20/20 random): SnapD | ESS Rx2 | SidehopL | SpinInPlace x3 |
ScootFwd | Tap UL | Tap UR | SnapU | Tap UR (facing ~02E0) | hold Z, Up 6 + A.

### Shortest so far: 6 steps (exhaustive <=4-step search + 2 turns), one short timed hold
ESS Lx3 | Tap DL | hold UL 5 frames then shield | ScootFwd   -> (-1435.6517, 371.8181) inside the 0x230 sliver
| SnapR (or Tap R) | ESS Rx1 (facing 023A) | tap target, settle | Up 5 + A.
Specific-ESS steps: 2. Clips with 0/5/15/30/60-frame waits between steps and 20/20 random waits; the UL hold
must be exactly 5 frames (4 and 6 fail). Footage: videos/laundry_6step.mp4. Search: lp/lp4.py.

### 4-step positions (lp4.py, exhaustive, in progress)
Exact (inside a sliver after 4 steps, counting "hold N frames then shield" as one step):
- ESS Lx3 | Tap DL | hold UL 5 + shield | ScootFwd -> (-1435.6517, 371.8181), tap 0x230 e=1 (finished by the 6-step setup above)
- ESS Lx6 | ScootR1 | hold DL 5 + shield | ScootFwd -> (-1435.8068, 380.8427) facing 3FED, holdz 0x310 e=0
  (no 1-2 turn finish; 3-turn search running)
- ESS Lx8 | Pin D | hold UL 2 + shield | ScootR1 -> (-1437.2139, 371.7802) facing 07F2, tap 0x340 e=1 (no 1-2 turn finish)
- ESS Lx8 | Pin D | hold UL 3 + shield | ScootR1 -> (-1435.4792, 380.6090) facing 07F1, holdz 0x2D0 e=0 (no 1-2 turn finish)
Near misses (no 1-2 turn finish found): ESS Lx6|Tap U|hold DL 6+shield (3 steps, 0.012 off, checked);
ESS Lx7|Tap D|hold UR 5+shield|ScootFwd (0.0034); ESS Lx8|Tap UR|hold U 4+shield|Backflip (0.0034);
ESS Lx4|Tap L|hold L 5+shield|ScootL1 (0.0096).

Note: earlier "no 1-2 turn finish" results for these positions came from finishturns.py runs that shared
/dev/shm temp files while running in parallel, so they were invalid. Fixed (per-process files + clean-replay
check on every hit); all positions are being re-run.
Real clip found from position G (7 steps, 2 specific-ESS steps, but timing-sensitive):
ESS Lx8 | Pin D | hold UL 3 + shield | ScootR1 | Tap U | SnapU | ESS Rx1 (facing 02DD) | hold Z | Up 4 + A.
Clips with 0/5/15-frame waits, fails with 30/60, 15/20 random waits (the camera drifts before Tap U).
Not better than the 6-step setup.
Re-run with the fixed finishturns.py (all clean-replay checked): none of these clip with 1-2 extra turns (snaps,
taps, spins, ESS 1-8): E, F, G, ESS Lx6|Tap U|hold DL 6+shield, ESS Lx7|Tap D|hold UR 5+shield|ScootFwd,
ESS Lx8|Tap UR|hold U 4+shield|Backflip, ESS Lx4|Tap L|hold L 5+shield|ScootL1.
New run-free 4-step position H: ESS Rx2 | Tap D | SidehopL | ScootFwd -> (-1436.7408, 362.4724) facing 224A,
holdz 0x280 e=2. No 1-2 turn finish; 3-turn search running.

### Pins are not free (Dec 12)
"Pin <dir>" (target, then hold Z + a direction for 150 frames) does NOT stop Link against a wall: with Z held he
keeps strafing, so the end position depends on the exact hold length. Every 4-step position using a pin
(F, G, I) needs an exact 150-frame hold and is unusable. Example: position I (ESS Rx1 | Pin L | Tap UL |
Backflip) + Tap UL | Tap UL | SpinInPlace x3 | hold Z | Up 4 clips with any waits between steps, but only if
Pin L is held exactly 150 frames (140-160 tested: only 150 works). lp4.py now has NOPINS=1 (and START=<index>
to resume); the search was restarted without pins. None of the earlier good setups use pins.
Position E 3-turn finish: ESS Lx6 | ScootR1 | hold DL 5 + shield | ScootFwd | SpinInPlace x3 | SnapR | ESS Lx1 |
hold Z | Up 4 + A (7 steps) clips only with zero waits between steps (5+ frame waits fail, 0/20 random) -> unusable.
Position E 3-turn search done: 5 finishes, all worse than the 6-step setup (one needs zero waits, four add 2 more ESS).
Run-free position H (ESS Rx2 | Tap D | SidehopL | ScootFwd): no finish with 1-3 turns.
New position J (no specific ESS): SpinInPlace x1 | ScootL1 | hold UL 3 + shield | Backflip -> (-1436.1425, 362.9839)
facing CE7D, holdz 0x230 e=2. No 1-2 turn finish; 3-turn search running.
Position J finishes found right after the Backflip (e.g. SnapU | ESS Rx6 | Tap DL, hold Z Up 6) are timing-fragile:
the camera is still swinging after the Backflip, so waiting before the next step changes the facing (3/20 random
waits clip; UL 2/4 frames fail). With the camera settled first (wait after Backflip): no finish with 1-3 turns.
New ESS-free position K: Tap DR | Tap D | hold D 5 + shield | ScootFwd -> (-1436.2911, 362.6024) facing 53DA,
holdz 0x240 e=2. Settled-camera finish: none with 1-2 turns; 3-turn search running.

### lp4 exhaustive <=4-step search: finished (Dec 12)
Every path of up to 4 steps (snaps, ESS L/R 1-8, spins 1-4, 8 taps, scoots, sidehops, backflip, Z-spins, and at most
one timed hold 1-30 frames + shield; pins excluded) was emulated. No 4-step path both lands in a clip spot AND
faces a clip-ready angle, so there is no 4-step setup with these moves. Exact clip-spot positions found:
A (finishable -> 6-step setup), E, H, H', J, K (+ pin-based F, G, I, which need an exact 150-frame hold).
Best result stays the 6-step setup: ESS Lx3 | Tap DL | hold UL 5 + shield | ScootFwd | SnapR | ESS Rx1 |
tap target | Up 5 + A.
Settled-camera re-check (wait after the last move, then 1-2 turns): A gives only the known SnapR|ESS Rx1 and
Tap R|ESS Rx1; E, H, H' (Tap D|ESS Rx2|SidehopL|ScootFwd): none. So no 5-step setup ending in a turn.
lp/lp5.py: search for 5-step setups ending in a move (<=3 steps, a turn into clip-ready facing, final move).
Position K (settled camera): no finish with 1-3 turns.
lp5 (5-step, ends in a move): stopped after the 4 snap first steps, no clip.

### Diagonal stick inputs banned (Dec 22)
Precise diagonal inputs (diagonal taps, diagonal timed runs, pins) are no longer allowed. Setups above that use
them are invalid: the 6-step (Tap DL, run UL), both 1-specific-ESS 9-step setups (Tap UR/UL/DL), the 2-ESS
setup (Tap DR/UL) and the 22-tap run-free setup (Tap UL). Still valid: the 12-tap run-free setup
(ESS Lx6 | Backflip | ScootFwd | ESS Lx1 | ScootFwd | Tap U | Tap L | ESS Lx1 | SpinInPlace x4 | ESS Rx4,
tap target, Up 5) - 10 steps, 4 specific-ESS steps, no timed holds.
The exhaustive <=4-step search already covered every diagonal-free path (subset of what it ran): its only
diagonal-free exact positions are ESS Rx2|Tap D|SidehopL|ScootFwd and Tap D|ESS Rx2|SidehopL|ScootFwd, with no
1-3 turn finish. lp4.py / lp5.py / finishturns.py take NODIAG=1; lp5 (5-step, ends in a move) re-run with it.
lp5 without diagonals (NODIAG=1 NOPINS=1, all first steps): finished, no 5-step setup ending in a move.
Combined with the <=4-step result, there is no diagonal-free setup of <=5 steps with these moves.
