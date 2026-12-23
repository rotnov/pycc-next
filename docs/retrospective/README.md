# Why development stopped at v0.13.0

Decided on 2026-12-23. pycc-next 0.13.0 is the last release; the code, the releases and
the documents stay as they are.

## What was measured

All of this is from 2026-12-22 on main 7714b9b (x86_64, CPython 3.15.0b4 locally), in
five reports under [`evidence/`](evidence/). The first four were written to plan the next
milestones; the fifth is an independent assessment that was told to treat every document
in this repository as a hypothesis and to verify by building and running.

1. **Strict mode compiles no real typed package.** Of 12 annotated pure-Python packages
   from PyPI, 0 build with strict `--ext` (55 of 160 modules, none with real logic); the
   assessment got 0 of 14. None of the first-pass diagnostics is an error `mypy --strict`
   reports. Of 50 small everyday programs that pass `mypy --strict`, strict mode builds 6.
   ([strict-coverage](evidence/strict-coverage.md),
   [independent-assessment](evidence/independent-assessment.md) section C)
2. **On library-shaped code the best case is parity with mypyc.** Measured in one
   process against mypyc on the same CPython: pycc-next is 2.6x-4.1x faster on loops over
   `int`, `float` and lists, equal on calls and sorting, and 1.4x-1.8x **slower** on
   objects with fields, a lexer over `str`, and `str` with `dict`. tomli's `loads`: mypyc
   1.56 ms, pycc-next's non-strict build 2.87 ms, CPython 3.24 ms.
   ([independent-assessment](evidence/independent-assessment.md) section C1,
   [tomli-vs-mypyc](evidence/tomli-vs-mypyc.md))
3. **Untyped library code does not get faster.** v0.10 to v0.13 each missed their targets
   there; without types, compiled code makes the same C-API calls as the interpreter
   ([compile-little](../design/compile-little.md), section 1).
4. **What does work:** statically inferable programs as standalone executables (7.9x-75x
   CPython on the benchmark programs, 1.02x-2.8x slower than Rust), and typed loops over
   numpy arrays in an extension module (a 2000x2000 stencil in 3.7 ms against vectorized
   numpy's 23.4 ms). The causes of the remaining gap to Rust are small and known
   ([rust-gap-int](evidence/rust-gap-int.md),
   [rust-gap-float-numpy](evidence/rust-gap-float-numpy.md)).

## Why that ends the project

- The design is an own runtime with conversion at the extension boundary. That is what
  makes loops fast, and it is why a `list`, `dict` or `Any` in a public signature is
  either a copy or a second representation. The stated primary artifact, an extension
  module for real libraries, does not fit it.
- The remaining niche is speeding up hot kernels and programs written for the compiler.
  A coding agent can now rewrite such a kernel in Rust and check it against the Python
  original with differential tests: Rust's speed, no restriction to a typeable subset,
  available today. The project that was to be the first real user took that route.
- Closing the coverage gap would take hundreds of pull requests plus four representation
  changes (objects, unions, the boundary, standard-library types) to reach, on library
  code, the speed of a free tool that already ships wheels for those libraries.

## What is in this directory

- [`evidence/`](evidence/): the five reports.
- [`typed-code-plan.md`](typed-code-plan.md): the plan for v0.14-v0.17 that was written,
  assessed and not adopted.
- [`prototypes/`](prototypes/): scripts, prototype diffs and probe programs behind the
  reports.

## Known defects left open

- README's comparison with mypyc and Cython on the benchmark programs times them as
  `python -c "import prog"`, interpreter start included, and pycc-next as a bare
  executable; see the note under that table.
- A non-strict native build of a binary tree over a `@dataclass` fails with
  `NameError: name 'insert' is not defined` where CPython prints the result
  (`prototypes/assessment/probes/27_tree.py`); filed as an issue.
- The open issues in the tracker.
