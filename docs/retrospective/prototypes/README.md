# Prototypes and scripts behind the retrospective

Kept as evidence for [the retrospective](../README.md) and the reports in `../evidence/`.
None of this is built or tested by CI; scripts hold paths from the machine they ran on.

- `rust-gap-int/`: `mk.sh`, `run.sh` (edited IR -> binary -> instruction count), `annot.py`
  (per-instruction counts on `objdump` output), `e3.py` (the unsigned-index rewrite, card
  C1), `e4.py` (`llvm.assume` injection), `proto_rt_dict.diff` and `proto_rt_list.diff`
  (runtime prototypes for cards R1-R3), variant programs.
- `rust-gap-float/`: `irbuild.sh`, `ndlink.sh`, `perinstr.py`, `tm.py`, `ndgep.py` (the
  element-stride rewrite, card C3), `nbody_sqrt.py`, `nbody_powf.rs`.
- `tomli/`: callgrind post-processing (`diff.py`, `instr.py`, `calls.py`, `callers.py`,
  `lines.py`), workloads, and `kern.py`, tomli's scanner without `Any`.
- `strict/`: `fetch.py`, `run.py`, `agg.py`, `rank.py`, `scan.py` (the package run, card
  T1) and `probes/` (`p` 85 feature probes, `m` 153 method probes, `q` 24 boundary probes,
  `res.tsv` their results at 7714b9b).
- `assessment/`: the independent assessment's 50 everyday typed programs (`probes/`), its
  in-process kernel benchmarks against mypyc (`ext/`) and drivers.
