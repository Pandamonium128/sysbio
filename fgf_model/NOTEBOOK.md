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

**Snapshot:** git tag `fgf-off` (after merging branch `fgf2-step2` into `fgf-loop`)
