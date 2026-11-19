# check_regression.py
# Regression test: run the model with all FGF weights at 0 and compare it
# with the saved baseline from the unmodified lab model.
# PASS = no NaNs and max abs difference < 1e-3 for every lab species.
# Run from any folder: python fgf_model/check_regression.py
import os
import sys

import numpy as np
from scipy.integrate import ode

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import snm_1_1_rev4  # noqa: E402
import snm_1_1_rev4_params  # noqa: E402

BASELINE_CSV = os.path.join(HERE, 'results', 'baseline', 'baseline_original.csv')
TOL = 1e-3
FGF_WEIGHTS = range(172, 176)  # i11, r163, r164, r165 (absent before Step 2)


def simulate(tau, ymax, y0, w, n, EC50, tspan=(0, 10)):
    """Same integrator settings and time steps as snm_1_1_rev4_run.py."""
    dt = tspan[1] / 150.
    r = ode(snm_1_1_rev4.ODEfunc).set_integrator(
        'vode', method='adams', order=10, rtol=0, atol=1e-6, with_jacobian=False)
    r.set_initial_value(y0, tspan[0]).set_f_params(tau, ymax, w, n, EC50)
    rows = []
    while r.successful() and r.t <= tspan[1]:
        r.integrate(r.t + dt)
        rows.append(r.y.copy())
    return np.array(rows)


def main():
    speciesNames, tau, ymax, y0, w, n, EC50 = snm_1_1_rev4_params.loadParams()
    w = np.array(w, dtype=float)
    for i in FGF_WEIGHTS:
        if i < len(w):
            w[i] = 0.0  # loop switched off

    results = simulate(tau, ymax, y0, w, n, EC50)

    with open(BASELINE_CSV) as f:
        base_names = f.readline().strip().split(',')
    baseline = np.loadtxt(BASELINE_CSV, delimiter=',', skiprows=1)

    n_lab = len(base_names)
    if list(speciesNames[:n_lab]) != base_names:
        print('FAIL: species order differs from baseline')
        return 1
    if results.shape[0] != baseline.shape[0]:
        print('FAIL: %d time points, baseline has %d' % (results.shape[0], baseline.shape[0]))
        return 1

    n_nan = int(np.isnan(results).sum())
    diff = np.abs(results[:, :n_lab] - baseline)
    max_diff = float(np.nanmax(diff))
    worst = base_names[int(np.nanargmax(diff.max(axis=0)))]

    print('Species: %d (baseline %d)' % (len(speciesNames), n_lab))
    print('NaNs: %d' % n_nan)
    print('Max diff from baseline: %.2e (worst: %s)' % (max_diff, worst))
    if n_nan == 0 and max_diff < TOL:
        print('PASS')
        return 0
    print('FAIL')
    return 1


if __name__ == '__main__':
    sys.exit(main())
