# Roadmap

Milestones in order. A milestone is done when every Accept item is met with evidence
(a commit, a CI run or a `bench/` measurement), then released with the `release` skill.


## Released

| Milestone | Released | Details |
|---|---|---|
| v0.1 — Restart | 2026-10-11 | [v0.1-v0.7](roadmap/v0.1-v0.7.md) |
| v0.2 — Rust speed, numpy, more Python | 2026-10-12 | [v0.1-v0.7](roadmap/v0.1-v0.7.md) |
| v0.3 — Packages, stdlib, everyday code | 2026-10-14 | [v0.1-v0.7](roadmap/v0.1-v0.7.md) |
| v0.4 — Fast untyped code, no leaks | 2026-10-16 | [v0.1-v0.7](roadmap/v0.1-v0.7.md) |
| v0.5 — Typed packages at native speed | 2026-10-16 | [v0.1-v0.7](roadmap/v0.1-v0.7.md) |
| v0.6 — Drop-in for real projects | 2026-10-17 | [v0.1-v0.7](roadmap/v0.1-v0.7.md) |
| v0.7 — Real-world Python: frameworks, Windows | 2026-10-17 | [v0.1-v0.7](roadmap/v0.1-v0.7.md) |
| v0.8 — Library code faster than CPython | 2026-10-21 | [v0.8](roadmap/v0.8.md) |
| v0.9 — Typed hot data, native end to end | 2026-10-21 | [v0.9](roadmap/v0.9.md) |
| v0.10 — Native dicts, exact errors, trustworthy numbers | 2026-10-30 | [v0.10](roadmap/v0.10.md) (accept 3 not met) |
| v0.11 — Imports faster than CPython | 2026-11-01 | [v0.11](roadmap/v0.11.md) (accept 1 and accept 4 for pystache not met) |
| v0.12 — Imports faster than CPython, finished | 2026-11-12 | [v0.12](roadmap/v0.12.md) (accept 1 and accept 3's import target not met) |
| v0.13 — Compile little, compile well | 2026-11-13 | [v0.13](roadmap/v0.13.md) (accept 1 on aarch64, accept 2 for pypng's PngSuite read and accept 3's model definition on aarch64 not met) |

## Direction from v0.14: typed code only

The work queue with one card per pull request is [typed-code](design/typed-code.md); the
measurements behind it are in [typed-code/evidence](design/typed-code/evidence/).

v0.10 to v0.13 tried to make untyped library code faster than CPython and each missed
its targets there: without types, compiled code makes the same C-API calls as the
interpreter ([compile-little](design/compile-little.md), section 1). That direction is
closed. The profile build and the regions stay and are regression gates, and v0.13's unmet
accepts (pydantic's import and model definition on aarch64, pypng's PngSuite read) are
dropped, not carried over.

Measured on 2026-12-22 at 7714b9b: strict mode builds none of 12 annotated pure-Python
packages from PyPI (55 of 160 modules, none with real logic), though tomli's scanner with
`Any` removed, built strict, runs 28% fewer instructions than mypyc's build. On the
benchmark programs pycc-next is 1.02x to 2.81x slower than Rust, and most of that has
small, prototyped causes.

## v0.14 — Typed loops near Rust

Cards P0, R1-R3, C1-C7. Accept, in `bench.yml` on both runners (baseline: bench run
43418938409, slower than Rust by fib 1.90x, mandelbrot 1.02x, nbody 2.05x, sieve 2.49x,
spectral_norm 1.43x, collections_bfs 2.81x on x86_64):
1. collections_bfs at most 1.8x slower than Rust, sieve at most 1.8x, nbody at most 1.4x
   (its Python source calls `math.sqrt`, like the Rust twin), spectral_norm at most 1.2x,
   stencil2d's kernel at most 1.2x.
2. fib and mandelbrot no slower relative to Rust than in the baseline run.
3. No benchmark program and none of the five packages' workloads slower relative to
   CPython than at v0.13.0, outside the runs' spread.

## v0.15 — See the whole problem; annotations resolve

Cards T1, T2, A1-A5, M1-M3. Independent of v0.14. Accept:
1. `bench/typed_packages.py` and the probe suite run in CI on compiler changes and publish
   per package the modules built and the diagnostics by code; a pull request that raises a
   package's count or breaks a passing probe fails.
2. Against the baseline recorded when T2 merges (reporting from every pass raises the
   count at that point): at least 40% fewer diagnostics in total, and none left from
   qualified names, aliases, `Final`, `Literal`, `typing` and `collections.abc` names.
3. At least 135 of 153 method probes pass (110 today) and 30 of 85 feature probes build
   strict `--ext` (18 today).

## v0.16 — Objects, unions and the boundary

Cards D1-D4, F2; each starts with a design file. Accept:
1. iniconfig, tomli and tomli_w build with strict `--ext` from unmodified sources and pass
   their own test suites against the build.
2. tomli's `loads` built strict is at least as fast as mypyc's build in `bench.yml` on
   both runners (v0.13: mypyc 1.33x / 1.35x faster than the profile build).
3. `docs/DEVIATIONS.md` lists every place a checked conversion raises where CPython would
   not.

## v0.17 — Everyday typed Python

Cards E1-E3, F1. Accept: 6 of the 12 packages build strict from unmodified sources and
pass their suites.
