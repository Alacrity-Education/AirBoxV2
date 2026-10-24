#!/usr/bin/env python3
"""Compare a new solver's output for a benchmark case against the stored openEMS reference.

    python3 compare.py <case> <out_dir> [fp=<fields_fp.npz>]

case     board20n_p7 | pi_ktest (folder next to this script, holds reference/)
out_dir  the new run's output folder, laid out like sim_pi.py writes it: <out_dir>/S.npz and <out_dir>/run_<k>/
         (port_ut_*, port_it_*, et, ht, waves.npz)
fp       optional fingerprint of the new run's field planes (fingerprint.py <out_dir>/run_<k> <fp>)

Reports, per quantity, the worst relative error: the excited S-matrix column over the band, the frequency-domain port
waves at the dump frequencies, the time-domain port voltages/currents and energy traces (over the common time span,
interpolated onto the reference time axis), and per-plane L2 / block-field differences of the curl-H planes.
Needs numpy only (plus the fingerprint file for the field check).
"""
import glob, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
case, out = sys.argv[1].rstrip('/'), sys.argv[2]
fp_new = next((a.split('=', 1)[1] for a in sys.argv[3:] if a.startswith('fp=')), None)
REF = os.path.join(HERE, case, 'reference')
K = int(np.load(os.path.join(REF, 'waves.npz'))['excite'])
run = os.path.join(out, f'run_{K}')
worst = {}

def rel(a, b):                                   # max |a-b| relative to max |b|
    return float(np.max(np.abs(a - b)) / max(np.max(np.abs(b)), 1e-300))
def report(key, err, note=''):
    worst[key] = err; print(f'  {key:28s} {err:9.2e}  {note}')

print(f'{case}: excitation port {K}, new output {out}')
r, n = np.load(os.path.join(REF, 'S.npz')), np.load(os.path.join(out, 'S.npz'))
assert np.allclose(r['f'], n['f']), 'S.npz frequency grids differ'
for i, name in enumerate(r['names']):
    report(f'S[{name},{r["names"][K]}]', rel(n['S'][i, K], r['S'][i, K]))
print(f'  max |S| dB difference in the excited column: '
      f'{np.max(np.abs(20 * np.log10(np.abs(n["S"][:, K]) + 1e-12) - 20 * np.log10(np.abs(r["S"][:, K]) + 1e-12))):.3f} dB')

r, n = np.load(os.path.join(REF, 'waves.npz')), np.load(os.path.join(run, 'waves.npz'))
for q in ('uf_inc', 'uf_ref', 'uf_tot', 'if_tot'):
    report(f'waves {q}', rel(n[q], r[q]), f'at {", ".join(f"{f / 1e9:g}" for f in r["f"])} GHz')

def trace(fn): return np.loadtxt(fn, comments='%')
for fr in sorted(glob.glob(os.path.join(REF, 'traces', '*'))):
    b = os.path.basename(fr); fn = os.path.join(run, b)
    if not os.path.exists(fn): print(f'  {b:28s} missing in the new run'); continue
    tr, tn = trace(fr), trace(fn)
    t1 = min(tr[-1, 0], tn[-1, 0]); m = tr[:, 0] <= t1
    vn = np.interp(tr[m, 0], tn[:, 0], tn[:, 1])
    report(f'trace {b}', rel(vn, tr[m, 1]), f'{m.sum()} samples to {t1 * 1e9:.2f} ns')

if fp_new:
    r, n = np.load(os.path.join(REF, 'fields_fp.npz')), np.load(fp_new)
    for k in sorted(x for x in r.files if x.endswith('/l2')):
        s = k[:-3]
        if s + '/l2' not in n.files: print(f'  {s:28s} missing in the new fingerprint'); continue
        report(f'{s} l2', rel(n[s + '/l2'], r[s + '/l2']))
        report(f'{s} blocks', rel(n[s + '/blocks'], r[s + '/blocks']))

w = max(worst, key=worst.get)
print(f'worst: {w} {worst[w]:.2e}')
