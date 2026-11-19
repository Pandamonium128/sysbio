# Lab Notebook

## 2026-11-17: Baseline reproduced

**Goal:** Run the lab's unmodified model in Python before adding FGF2.

**What we did**
- Copied the lab's Python model into `fgf_model/`.
- Fixed a bug that only affects Python: the Hill function took a negative number
  to a fractional power and produced NaN. MATLAB handles this with complex numbers;
  Python doesn't. We now compute K^n directly. The math is identical.
- Ran the model at rest (all inputs at baseline weight 0.1).

**Result**

![Baseline key nodes](results/baseline/baseline_key_nodes.png)

All nodes settle to low, steady activity at baseline. Raw output:
[baseline_original.csv](results/baseline/baseline_original.csv).

**Snapshot:** git tag `baseline`

## 2026-11-18: FGF2 loop added, switched off

**Goal:** Add FGF2 and its receptor FGFR to the model without changing anything the lab built.

**What we did**
- Added 2 species: FGF2 (index 109, tau 1) and FGFR (index 110, tau 0.1).
- Added 4 reactions, copying the lab's ET-1 loop. All weights are 0, so the loop is off:
  - i11: => FGF2 (outside source; on value 0.1)
  - r163: AP1 => FGF2 (the cell makes FGF2; on value 0.8)
  - r164: FGF2 => FGFR (on value 1)
  - r165: FGFR => Grb2 (rejoins the relay chain to Ras; on value 1)
- Added `x = max(x, 0)` to the Hill function, so tiny negative solver steps cannot produce NaN.
- Wrote `check_regression.py`: runs the model with the loop off and compares it with the baseline.
- Rewrote the run script: a reusable `simulate()` function, an `FGF_LOOP` on/off switch,
  and output folders per scenario. It refuses to write into `results/baseline/`.
- Copied the lab's Netflux table to `fgf_model/snm_1_1_rev4.xlsx` and added the new rows.
  Literature references for the new rows are still to add.

**Result**

Regression test with the loop off: 111 species, 0 NaNs, max difference from baseline
2.5e-5 (limit 1e-3). PASS. The small difference comes from the solver taking slightly
different time steps with 2 extra species, not from a change in the model.

Compared with the lab's original ODE file, only our additions, the Hill function fix and
the clamp differ.

### Design rationale

**How a rule becomes an equation (Netflux)**

Every species gets one equation of the same form:

    dy/dt = ( f(inputs) * ymax - y ) / tau

- `f(inputs)` is a number from 0 to 1: how strongly the species' inputs push it on.
  The species moves toward `f * ymax`. `tau` sets how fast (0.1 signaling, 1 ligands, 10 genes).
- Each rule in the reaction table becomes a piece of `f`:

| Rule in the table | Meaning | Code | Math |
|---|---|---|---|
| `=> B` | outside input | `w` | constant weight (0.1 = at rest) |
| `A => B` | A activates B | `act(A)` | normalized Hill curve: 0 at A = 0, w/2 at A = EC50, w at A = 1 |
| `!A => B` | A inhibits B | `inhib(A)` | `w - act(A)`: high when A is low |
| two rows with the same target | either input is enough (OR) | `OR(a, b)` | `a + b - a*b` |
| `A & C => B` | both inputs needed (AND) | `AND(...)` | product of the terms |

Our three new or changed equations, read in words:

- `dydt[FGF2]`: FGF2 rises when the outside input (i11) OR AP1 (r163) is active. tau 1, like ET1.
- `dydt[FGFR]`: FGFR follows FGF2 (r164). tau 0.1, like the ET1 receptor ETAR.
- `dydt[Grb2]`: Grb2 rises when (FAK AND Src), the lab's rule r111, OR FGFR (r165) is active.

**What we added, and why**

- **4 activation rules, no inhibition rules.** Each step of the loop is an activation in the cell:
  AP-1 switches on the FGF2 gene, FGF2 binds and activates FGFR, and FGFR recruits Grb2.
  Each rule copies the matching rule in the lab's ET-1 loop (i9, r7, r46), with the same
  weights (input 0.1, feedback 0.8, internal 1), n = 1.25 and EC50 = 0.6, and the same tau
  values. We did not invent any parameter values.
- **FGFR connects at Grb2**, not directly at Ras or ERK. In cells, FGFR recruits Grb2 (through
  the docking protein FRS2), and Grb2 activates Ras through SOS. The lab model already has
  Grb2 => Ras, so the loop enters the relay chain at the correct point. FRS2 is left out, which is
  a normal simplification for this type of model.
- **OR, not AND, at Grb2.** FGFR can recruit Grb2 without FAK and Src, so either route alone should
  be enough. An AND would also have broken the lab model: with the loop off, FGFR = 0, and an AND
  would hold Grb2 at 0.
- **An outside FGF2 input (i11)**, like the lab's ET-1 input i9. It lets us test FGF2 from other
  cells, and gives FGF2 the same low resting input (0.1) as every other input when the loop is on.

**What we did not change, and why**

- **The only existing rule we touched is Grb2**, and only by adding an OR term. With w[175] = 0
  that term is 0, and `OR(x, 0) = x`, so Grb2 behaves exactly as in the lab model.
- **No other rule, weight or parameter changed.** All new species and reactions go at the end of
  each array, so no existing index moved.
- **No new brakes.** The loop relies on the brakes already in the lab model:
  - ERK inhibits its own activator MEK1 (`!ERK & Raf => MEK1`).
  - AT2R blocks the ROS route to ERK (`ROS & !AT2R => ERK`).

  Real cells also have FGF-specific brakes (for example the Sprouty and DUSP6 proteins, and
  removal of FGFR from the cell surface). We left them out, because adding them would mean new
  species and parameters with no lab template. This is a limitation: the model may overestimate
  how strongly the loop can sustain itself.
- **Two code fixes that do not change results:** the Hill function computes K^n directly (Step 1),
  and `act()` clamps its input at 0, so tiny negative solver steps cannot produce NaN.

**Why we can move on to Step 3**

1. With the loop off, the model reproduces the lab's baseline: 0 NaNs, max difference 2.5e-5
   (limit 1e-3). The difference is a solver step-size effect from the 2 extra species.
2. Compared with the lab's original ODE file, the only lines that differ are our additions,
   the Grb2 OR term and the two code fixes.
3. So the loop-off model is the lab's model. In Step 3, any difference between "loop on" and
   "loop off" comes from the FGF2 loop alone.

**Snapshot:** git tag `fgf-off` (on `fgf-loop`)

## 2026-11-18: Step 3, FGF2 loop on vs. off

**Goal:** Does the FGF2 loop change the cell's response, at rest and after AngII stimulation?

**What we did**
- Ran the full network 4 times for T = 100 (long enough for proMMP2, tau = 10, to settle):
  loop off / on × AngII input 0.1 (rest) / 0.7 (stimulated).
- Script: `step3_loop_on_off.py`. Loop "on" uses the weights in `FGF_ON` (0.1, 0.8, 1, 1).

**Result**

![Step 3: loop off vs. on](results/step3_loop_on_off/step3_loop_on_off.png)

Final values at T = 100 (all species:
[step3_loop_on_off_final_values.csv](results/step3_loop_on_off/step3_loop_on_off_final_values.csv)):

| Node | rest, off | rest, on | AngII, off | AngII, on | Change with AngII |
|---|---|---|---|---|---|
| ERK | 0.025 | 0.026 | 0.290 | 0.300 | +3% |
| AP1 | 0.022 | 0.023 | 0.502 | 0.517 | +3% |
| FGF2 | 0 | 0.106 | 0 | 0.396 | loop active |
| FGFR | 0 | 0.054 | 0 | 0.290 | |
| Grb2 | 0 | 0.024 | 0.001 | 0.196 | |
| Ras | 0.050 | 0.057 | 0.539 | 0.594 | +10% |
| proMMP2 | 0.019 | 0.020 | 0.645 | 0.676 | +5% |

**Interpretation**
- AngII switches the loop on: FGF2 rises from 0.106 at rest to 0.396.
- The loop amplifies the AngII response, but only a little: Ras +10%, ERK +3%, proMMP2 +5%.
  The effect shrinks along the chain from Ras to ERK.
- Likely reasons (not yet tested): AngII already drives Ras strongly through AT1R, so the extra
  FGFR input through the OR gate adds less; and ERK's negative feedback on MEK1 damps the change.
- At rest the loop does almost nothing. The FGF2 at rest comes mostly from the outside input (0.1).

**Collagen: how the loop reaches it**

The lab's collagen rules are `smad3 & CBP & !epac => proCI` (r50) and `SRF => proCI` (r95), and the
same for proCIII. CBP stays near 1, and SRF stays near 0 in these runs, so collagen follows smad3.
The loop reaches smad3 through AP-1:

    AP1 => latentTGFB (r58)  and  AP1 => proMMP2 (r29)
    proMMP2 & latentTGFB => TGFB (r2: MMP2 activates latent TGF-beta)
    TGFB => TGFB1R => smad3 => proCI, proCIII

| Node (AngII, T = 100) | loop off | loop on | Change |
|---|---|---|---|
| latentTGFB | 0.395 | 0.410 | +4% |
| proMMP2 | 0.645 | 0.676 | +5% |
| TGFB (active) | 0.260 | 0.281 | +8% |
| smad3 | 0.092 | 0.100 | +9% |
| proCI (collagen I) | 0.045 | 0.050 | +10% |
| proCIII (collagen III) | 0.045 | 0.050 | +10% |

- The loop raises collagen about twice as much as MMP2 (+10% vs. +5%). Active TGF-beta needs both
  MMP2 and latent TGF-beta (an AND rule), and the loop raises both, so the small increases compound.
- Collagen stays low overall (0.05): in this model AngII alone is a weak collagen driver.
  Direct TGF-beta input (w[1]) acts on smad3 more directly; not yet tested here.
- proCI is still rising slightly at T = 100, so the steady-state difference may be a little larger.
  At rest (gray lines), the loop has no effect on TGF-beta or collagen.

**Open questions**
- Does FGF2 stay high after AngII is removed (self-sustaining loop)?
- Does the loop matter more when AT1R is reduced (ARB)?
- Does the loop amplify collagen more when TGF-beta input is also raised (as after MI)?
- How sensitive is the result to the feedback weight (0.8)?
