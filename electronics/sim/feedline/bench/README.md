# Solver benchmark cases (for the GPU FDTD port)

Two frozen openEMS cases with known CPU runtime, each self-contained: geometry, stackup, ports, the exact `sim_pi.py`
that produced the reference (commit faa1bc8), and the reference outputs to validate a new engine against.

> The generated data (`ems/geometry/`, `fab/stackup.json`, `reference/`) was removed from the working tree to keep
> the repo to method and scripts; it is still in history at commit 7bb8548 (`git checkout 7bb8548 -- bench/`).

| case | what | mesh | dt | steps | solver time | wall | rate |
|---|---|---|---|---|---|---|---|
| `board20n_p7` (production) | whole-board 20 µm model, antenna feed + tuning network, 8 ports, excite C7 | 921×708×44 = 28.69 Mcells | 21.97 fs | 104 258 (−60 dB end criterion) | 14 310.7 s | **4.21 h** | 208 MC/s |
| `pi_ktest` (quick check) | antenna-area cut-out, same physics, 8 ports, excite modem | 337×227×40 = 3.06 Mcells | 37.20 fs | 40 000 (fixed, `--nrts`) | 564.6 s | **9 min 45 s** | 217 MC/s |

Reference machine: ravencogitator1, Intel Core Ultra 9 285K, 8 threads pinned to the P-cores (CPUs 0–7), DDR5,
openEMS v0.0.36-142-g32c5c6b in the `gerber2ems` Docker image (SSE `v4sf` engine, no AVX path, no MPI).
A second production data point: `board20n` port 4, same model, 115 090 steps in 15 777.6 s (4.62 h) —
its log is in `board20n_p7/reference/`. Other hosts on the same model: i7-12900H 178–181 MC/s, i7-12700H 187 MC/s,
TR 1950X 120–130 MC/s.

Physics in both cases: FR-4 prepreg/core with tanδ as conductivity at `--fref`, copper as lossy ConductingSheet
(σ 5.8e7 S/m, real thickness; this is what costs ~2.8× vs. PEC — 650 vs. 210 MC/s here), 20 µm solder mask
(εr 3.8, tanδ 0.02), lumped 50 Ω ports on one mesh line, the SMD parts' land gaps as gap ports. The engine must
support: rectilinear graded mesh, PEC/ConductingSheet polygons, lossy dielectrics, lumped ports, first-order MUR
absorbing boundary on all six faces, Gaussian excitation, voltage/current probes and frequency-domain field dumps (curl-H planes).

## Running the reference

From inside the case folder (`sim_pi.py` reads `<variant>/ems/geometry/geometry.xml`, `<variant>/fab/stackup.json`
and `<variant>_pads.json` relative to itself):

```sh
cd bench/board20n_p7
docker run --rm --user "$(id -u):$(id -g)" --cpuset-cpus=0-7 -e HOME=/tmp -v "$PWD:/work" -w /work \
  --entrypoint /home/docker/opt/openEMS/venv/bin/python gerber2ems \
  sim_pi.py board20n 7 --line=1 --gap=1 --tand=1 --cu=5.8e7 --mask=20,3.8,0.02 --nrts=120000 --tsf=0.9 \
  --kdump=all --fdump=0.725,0.87,1.75,1.9,2.535,3.5 --threads=8 --out=nport_gap_p7dup

cd bench/pi_ktest
docker run ... sim_pi.py pi_void_neck 0 --line=1 --gap=1 --tand=1 --cu=5.8e7 --mask=20,3.8,0.02 --nrts=40000 \
  --tsf=0.9 --threads=8 --kdump=all --hdump=0,30,0,25 --fdump=0.87,1.75 --out=ktest
```

The run writes `<variant>/<out>/S.npz` and `<variant>/<out>/run_<k>/` (port traces, energy traces `et`/`ht`,
`waves.npz`, field planes). `sim_pi.py` also writes `geometry_stripped.xml` there — the exact CSXCAD model the
engine sees, which is the easiest input for a GPU engine that reads openEMS XML.

## Timing comparison

`board20n_p7` stops on the −60 dB energy criterion, so its step count depends on numerics; compare engines by the
solver line `Time for N iterations with M cells : T sec` (→ MC/s), or force a fixed count with `--nrts` and the end
criterion off. `pi_ktest` is always exactly 40 000 steps. Mesh, cell count and dt must match the table above.

## Validating results

```sh
python3 bench/fingerprint.py <out>/run_<k> new_fp.npz          # needs vtk (tools/py.sh bench/fingerprint.py ...)
python3 bench/compare.py board20n_p7 <variant>/<out> fp=new_fp.npz
```

`compare.py` prints the worst relative error per quantity: the excited S-matrix column (371 points), the port waves at
the dump frequencies, every time-domain port voltage/current and the E/H energy traces (interpolated onto the reference
time axis), and per-plane L2 norm and 64×64 block-averaged complex field of the curl-H planes (7 layers × 6 frequencies
for `board20n_p7`). openEMS itself runs in single precision; a correct float32 GPU port should land at
round-off level on the traces and well under 0.1 dB on the S column. The reference compared against its own source run reads 0.

`reference/` contents: `S.npz` (only column k is from this run), `waves.npz`, `ports.json`, `traces/` (all
`port_ut_*`, `port_it_*`, `et`, `ht`), `fields_fp.npz` (fingerprint of the 809 MB field output, which stays local
in `board20n/nport_gap_p7dup/run_7`), and the original logs.
