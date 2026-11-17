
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
## 2026-11-17: Baseline reproduced

**Goal:** Run the lab's unmodified model in Python before adding FGF2.
EOF
