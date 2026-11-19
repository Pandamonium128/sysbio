# step3_loop_on_off.py
# Step 3: does the FGF2 loop change the response?
# Four runs of the full lab network (+ FGF2/FGFR):
#   loop off / on  x  at rest (AngII input 0.1) / AngII stimulated (0.7)
# Saves a 6-panel figure (incl. TGFB and collagen I) and a CSV of final values to results/step3_loop_on_off/.
import os

import numpy as np
import matplotlib.pyplot as plt

from snm_1_1_rev4_run import simulate, INPUTS, FGF_ON, RESULTS

SCENARIO = 'step3_loop_on_off'
T = 100                      # long enough for gene products (tau = 10) to settle
ANGII_STIM = 0.7
NODES = ['ERK', 'AP1', 'FGF2', 'proMMP2', 'TGFB', 'proCI']   # proCI = collagen I

CONDITIONS = {               # name: (AngII input weight, color)
    'rest': (0.1, 'tab:gray'),
    'AngII': (ANGII_STIM, 'tab:red'),
}
LOOP = {                     # name: (weight overrides, line style)
    'off': ({}, '--'),
    'on': (FGF_ON, '-'),
}


def main():
    outdir = os.path.join(RESULTS, SCENARIO)
    os.makedirs(outdir, exist_ok=True)

    runs = {}
    for cond, (angii, _) in CONDITIONS.items():
        for loop, (fgf_w, _) in LOOP.items():
            w = dict(fgf_w)
            w[INPUTS['AngII']] = angii
            names, t, y = simulate(w_overrides=w, T=T)
            if np.isnan(y).any():
                raise RuntimeError('NaN in run %s / loop %s' % (cond, loop))
            runs[cond, loop] = y

    # Figure: one panel per node; color = condition, line style = loop
    fig, axes = plt.subplots(3, 2, figsize=(9, 9.5), sharex=True)
    for ax, node in zip(axes.flat, NODES):
        i = names.index(node)
        for (cond, loop), y in runs.items():
            ax.plot(t, y[:, i], LOOP[loop][1], color=CONDITIONS[cond][1],
                    label='%s, loop %s' % (cond, loop))
        ax.set_title(node)
        ax.set_ylim(bottom=0)
    for ax in axes[-1]:
        ax.set_xlabel('Time')
    for ax in axes[:, 0]:
        ax.set_ylabel('Fractional activation')
    axes[0, 0].legend(fontsize=8)
    fig.suptitle('FGF2 loop off vs. on, at rest and with AngII (input %.1f)' % ANGII_STIM)
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, SCENARIO + '.png'), dpi=150, bbox_inches='tight')

    # Final values (end of run) for every species and run
    header = ['species'] + ['%s_loop_%s' % key for key in runs]
    rows = [[name] + ['%.6f' % y[-1, i] for y in runs.values()] for i, name in enumerate(names)]
    with open(os.path.join(outdir, SCENARIO + '_final_values.csv'), 'w') as f:
        f.write(','.join(header) + '\n')
        for row in rows:
            f.write(','.join(row) + '\n')

    # Short summary in the terminal
    print('Final values at T = %g' % T)
    print('%-11s' % 'node' + ''.join('%16s' % ('%s/%s' % k) for k in runs))
    for node in NODES + ['FGFR', 'Grb2', 'Ras', 'latentTGFB', 'smad3', 'proCIII']:
        i = names.index(node)
        print('%-11s' % node + ''.join('%16.3f' % y[-1, i] for y in runs.values()))
    return fig


if __name__ == '__main__':
    main()
    plt.show()
