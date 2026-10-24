#!/usr/bin/env python3
"""Compact fingerprint of a run's frequency-domain field planes, for comparing solvers without keeping GBs of fields.

    python fingerprint.py <run_dir> <out.npz> [blocks=64]

For every <plane>_f=<Hz>_abs.vtr / _arg.vtr pair in run_dir (curl-H j_* planes, H planes h_*): the complex field is
block-averaged onto a blocks x blocks grid per component (mean of the complex value inside each block of the plane's
own grid; the grid itself is recorded) and stored as complex64, plus the full-resolution L2 norm and max |value| per
component. Needs numpy + vtk (the gerber2ems container's python: tools/py.sh bench/fingerprint.py ...).
"""
import glob, os, re, sys
import numpy as np
from vtkmodules.vtkIOXML import vtkXMLRectilinearGridReader
from vtkmodules.util.numpy_support import vtk_to_numpy

run, out = sys.argv[1], sys.argv[2]
NB = int(sys.argv[3].split('=')[1]) if len(sys.argv) > 3 else 64

def read(fn):
    r = vtkXMLRectilinearGridReader(); r.SetFileName(fn); r.Update(); g = r.GetOutput()
    pd = g.GetPointData(); arr = pd.GetArray(0)
    x, y = vtk_to_numpy(g.GetXCoordinates()), vtk_to_numpy(g.GetYCoordinates())
    a = vtk_to_numpy(arr).astype(np.float64).reshape(len(y), len(x), -1)
    return x, y, a, arr.GetName()

res = {}
for fa in sorted(glob.glob(os.path.join(run, '*_f=*_abs.vtr'))):
    stem = os.path.basename(fa)[:-len('_abs.vtr')]
    fg = os.path.join(run, stem + '_arg.vtr')
    if not os.path.exists(fg): continue
    x, y, A, name = read(fa); _, _, G, _ = read(fg)
    F = A * np.exp(1j * G)                                    # complex field (ny, nx, ncomp)
    bx = np.minimum((np.arange(len(x)) * NB) // len(x), NB - 1); by = np.minimum((np.arange(len(y)) * NB) // len(y), NB - 1)
    blk = np.zeros((NB, NB, F.shape[2]), complex); cnt = np.zeros((NB, NB))
    np.add.at(blk, (by[:, None], bx[None, :]), F); np.add.at(cnt, (by[:, None], bx[None, :]), 1)
    blk /= np.maximum(cnt, 1)[..., None]
    res[f'{stem}/blocks'] = blk.astype(np.complex64)
    res[f'{stem}/l2'] = np.sqrt((np.abs(F) ** 2).sum(axis=(0, 1)))
    res[f'{stem}/max'] = np.abs(F).max(axis=(0, 1))
    res[f'{stem}/grid'] = np.array([len(x), len(y), x[0], x[-1], y[0], y[-1]])
    print(f'{stem}: {name} {F.shape}, l2 {res[stem + "/l2"]}', flush=True)
np.savez_compressed(out, **res)
print(f'wrote {out}: {len([k for k in res if k.endswith("/l2")])} planes')
