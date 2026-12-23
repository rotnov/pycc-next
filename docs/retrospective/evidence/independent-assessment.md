# Independent assessment of pycc-next (branch docs/typed-code-plan, 1e5e1363)

Method: I did not read AGENTS.md/CLAUDE.md of the repo and treated every document as a claim.
Everything tagged VERIFIED was run or read by me on this machine (x86_64, 4 cores, CPython
3.15.0b4, mypyc 2.3.1 built for the same 3.15, rustc 1.97.1, existing release `pycc 0.13.0`).
INFERRED = my reasoning from verified facts. Scratch work, probes and logs:
docs/retrospective/prototypes/assessment/ (probes/, ext/, bench/, pk2/, pkout_strict/).
The repository was not modified (`git status` clean at the end).

Not verified: that the test suite is green (I did not run `cargo test`), CI numbers, arm64/macOS/
Windows, Cython numbers, the prototype savings in the evidence files (they need a rebuild).

## Summary

- The diagnosis in the new plan is accurate and honest; I reproduced its key numbers.
- The goal as stated ("unmodified typed PyPI packages, strict, extension module, at least mypyc
  speed") is the wrong target for this architecture: after a very large build-out it lands at parity
  with mypyc, a free incumbent that already ships wheels for the plan's flagship package (tomli).
- The compiler has a real, narrow strength that the plan does not make its goal: statically
  inferable algorithmic programs as standalone binaries, and typed loop kernels (especially over
  numpy buffers) as abi3 modules.
- Verdict: continue, but with a different goal and a reordered plan (section F). Confidence ~75%.

## A. What the project is actually trying to do

What the code does (VERIFIED by building and running):
1. A whole-program static compiler for a monomorphic subset of Python with its own runtime (tagged
   63-bit ints with bigint promotion, UTF-8 `str`, native list/dict/set with a per-container element
   "kind", refcounting), LLVM back end. No CPython in the binary (`ldd fib.bin`: libc, libm only).
2. A large CPython bridge around it: `--ext` abi3 modules (`Py_LIMITED_API 0x030D0000`,
   src/ext_build.rs:107), embedded libpython for stdlib imports, per-function CPython fallback
   (`--non-strict`), profile-selected compilation and "regions". About 60k lines of Rust in src/
   plus 19.6k lines of C.

So the real product is "a fast compiler for statically typeable programs, plus a second system that
makes untypeable code run through CPython". The second system is what v0.4-v0.13 worked on.

Where the stated goals disagree (all VERIFIED by reading/running):
- README: "Target: a CPython extension module you import". Every headline benchmark is a native
  executable, not an extension module. The strict extension boundary cannot export
  `def dot(a: list[float], b: list[float]) -> float` (C0003).
- README "Status: 0.9"; Cargo and binary say 0.13.0. CLI help says `--static-libpython` needs
  "CPython 3.14"; the oracle is 3.15; the abi3 floor is 3.13.
- Roadmap title "v0.5 - Typed packages at native speed (released)" vs the new roadmap's own
  "strict mode builds none of 12 annotated packages".
- "Typed Python": the showcase result (191/200 corpus programs pass strict, which I reproduced with
  `bench/corpus.py`: 191 pass, 9 compile failures) is on *unannotated* competitive-programming
  scripts. Strict mode is "statically inferable", not "annotated". On annotated everyday code it does
  far worse (section C).
- README's "Why" table compares Python, mypy, Cython, pycc-next and omits mypyc, the one tool that
  ticks the same four boxes (standard syntax, type errors stop the build, native code, types drive
  speed). mypyc docs, fetched: "You can't compile code that generates mypy type check errors";
  "Existing code with type annotations is often 1.5x to 5x faster".
- 13 milestones were released in 33 days (2026-10-11 to 11-13), with themes swinging between
  "Rust speed", "fast untyped code", "typed packages", "drop-in for real projects", "imports faster
  than CPython"; v0.10-v0.13 each record unmet accepts. One commit since 2026-11-13: the plan.

## B. Is the problem statement right?

Four clauses, judged separately:

1. "Compile typed Python ahead of time to native code" - well posed, and worthwhile for kernels and
   for programs written to be compiled.
2. "Type mismatch is a compile error" - not a differentiator. mypy/pyright/ty/pyrefly already give
   the check, and mypyc already refuses to build on a mypy error. It is also a hidden second
   project: it needs a PEP 484-complete checker. pycc's own checker (pycc_types, 95k lines) rejects
   44 of my 50 `mypy --strict`-clean programs and all 14 packages; none of those refusals is a type
   error. Example (VERIFIED): `def half(x: float) -> float`, `half(3)` is "expects float, got int",
   and the built extension raises TypeError on `mean_sq(4, 1)` where CPython and mypyc return 3.5.
   That choice follows from "exact oracle" (CPython would print `1`, an f64 prints `1.0`), and it
   breaks ordinary callers.
3. "CPython as the exact oracle" - a good discipline and the project's most valuable habit. Where
   code compiles the fidelity is high (VERIFIED: bigints, hashes, set iteration order, float repr,
   exception text all matched in my checks). It cannot be exact at the edges and the docs say so in
   150 table rows: boundary TypeErrors, deep recursion segfaults (VERIFIED: rc 139 where CPython
   raises RecursionError), no tracing. Fine, as long as it is described as "exact for type-correct
   programs".
4. "Extension module as the primary artifact" - this is the clause that does not fit. The
   architecture is the Codon/Shed Skin model (own runtime, conversion at the boundary), not the
   mypyc/Cython model (CPython objects everywhere). A separate runtime is what gives Rust-like
   loops; it is also what makes every `list`/`dict`/`Any` in a public signature a copy or a second
   representation. The project's own DEVIATIONS.md states it: "by design: a container parameter
   would be a copy of the caller's container".

Who would use it, and what they have today:
- Library authors with annotated pure-Python packages: mypyc. VERIFIED on PyPI: tomli 2.5.0, black,
  mypy, charset-normalizer ship compiled wheels. Even so, mypyc adoption is small; this market is
  thin, and the CPython JIT (reported 4-12% geomean in 3.15) erodes 1.2x-class wins.
- People with numeric loops: NumPy, Numba (JIT, heavy dependency; its AOT module `numba.pycc` is
  pending deprecation with no replacement named, per Numba's deprecation page), Cython, or a Rust
  rewrite. Here pycc has something: plain annotated Python, AOT, an abi3 wheel, no JIT.
- People who want a small fast binary from a Python program: Nuitka/PyInstaller bundle CPython;
  Codon is fast but documents 64-bit ints and different data representations; SPy is explicitly a
  different language. "Exact Python semantics, 0.5 ms startup, no interpreter" is pycc's and nobody
  else's.

Better-posed goal: "A compiler for statically typeable Python programs and kernels with exact
CPython results. Two artifacts: a standalone executable, and a kernel module whose public
signatures use scalars, `str`, buffers/ndarrays and own classes (containers by explicit copy)."
Acceptance on programs written for it and on kernels against mypyc/Numba/Cython, not on unmodified
PyPI packages.

## C. Is the goal achievable?

### C1. Typed scripts and kernels - largely yes; breadth is the gap

Native executables, median wall time, my runs (VERIFIED; same order as the README):

| program | CPython | pycc | Rust -O | pycc Ir / Rust Ir (callgrind) |
|---|---|---|---|---|
| fib(32) | 0.279 s | 0.0131 | 0.0094 | 141M / 70M |
| mandelbrot | 1.084 | 0.0391 | 0.0383 | 335M / 221M |
| nbody | 2.258 | 0.0667 | 0.0272 | 644M / 295M |
| sieve | 0.760 | 0.0530 | 0.0255 | 594M / 165M |
| spectral_norm | 0.744 | 0.0206 | 0.0101 | 245M / 106M |
| collections_bfs | 0.743 | 0.1371 | 0.0524 | 1950M / 566M |

The plan's instruction-count table reproduces within 3% on all six.

Strict `--ext` modules against mypyc, in-process, same CPython 3.15 (VERIFIED; best of 5-7):

| kernel | CPython | mypyc | pycc strict | pycc vs mypyc |
|---|---|---|---|---|
| fib(32) | 165 ms | 11.0 | 11.0 | tie |
| collatz longest(200000) | 988 | 109 | 88 | 1.2x faster |
| 1e6 calls from Python | 625 | 75.5 | 72.6 | tie |
| float loop mean_sq(5e6) | 153 | 12.1 | 3.0 | 4.0x faster |
| sieve(2e6), list[bool] | 83 | 59 | 18 | 3.3x faster |
| matmul trace, list[list[float]] | 7.1 | 3.3 | 0.8 | 4.1x faster |
| lcs 1200x1200, list[int] + str | 68 | 31 | 12 | 2.6x faster |
| sort ints and tuples | 81-89 | 73 | 73 | tie |
| objects with float fields (simulate) | 137 | 4.8 | 6.7 | 1.4x slower |
| class Lexer over str (count_words) | 55 | 6.6 | 10.9 | 1.65x slower |
| str + dict tokenizer | 15.0 | 7.7 | 14.1 | 1.8x slower, about CPython |

Two consequences:
- The plan's finding 2, "Where strict does compile, it wins", is false as a general statement. It
  wins on int/float/list loops, ties on calls and sorting, and loses on str/dict/object code, which
  is what libraries are made of.
- README's "vs mypyc" column (fib "2.62x faster") is an artifact of method: mypyc is timed as
  `python -c "import prog"` including about 14.4 ms of interpreter start (measured), pycc as a bare
  binary (11.2 ms total). In-process the two are equal on fib.

Breadth (VERIFIED): I wrote 50 small `mypy --strict`-clean programs of everyday kinds (dataclasses,
Optional, unions, dict of lists, str methods, custom exceptions, generators, closures/lambdas,
Protocol, generics, ABC, enum/match, NamedTuple, re, json, files, bytes, datetime, kwargs,
comprehensions, dunders, itertools, heapq, logging, async, decorators, numpy).
- Strict native: 6 of 50 build and match CPython; 44 refused. First refusals include things far
  more basic than the plan's headline list: a `lambda` as a value, `zip`, `list(...)`, `type()`,
  `round`, `hasattr`, `x is y` on lists, tuple `+`, `with`, empty-list inference, `int` passed for
  `float`, an abstract method satisfied by an intermediate class (a false refusal, 11_abc).
- `--non-strict`: 46 of 50 match CPython, 3 refused, and 1 wrong result: a BST over a `@dataclass`
  dies with `NameError: name 'insert' is not defined` (27_tree, also with libpython 3.15).

### C2. Real typed libraries from PyPI - not with this plan in a way that matters

VERIFIED: strict `--ext --select all` on the plan's 12 packages plus attrs and click, fetched by me
from PyPI: 0 of 14 build; 56 modules build, all `__init__`/version/table modules; 1039 errors, 784
of them C0001 ("valid Python, not supported"). This matches the plan's "0 of 12, 55 of 160".

VERIFIED: tomli, my document, ms per `loads`: CPython 3.24, pycc non-strict `--select all` 2.87,
mypyc 1.56. `dot(list[float], list[float])` with 1e6 elements: CPython 21.5 ms, mypyc 5.0, pycc
strict refused, pycc non-strict 39.0 (slower than the interpreter on fully typed code).

Why this is structural (INFERRED from the above and from reading the code):
- Library code is `dict[str, Any]`, `str`, unions, protocols, decorators, stdlib objects. For those
  values a type buys little: compiled code makes the same C-API calls as the interpreter. That is
  the project's own conclusion about untyped code, and it applies equally to `Any`-typed code.
- Strict is all-or-nothing per build and the sources must be unmodified, so one metaclass,
  `globals()`, conditional `def` or dynamic import anywhere means no artifact. Reaching "6 of 12
  unmodified" needs near-total language coverage, which in practice means the object fallback the
  new direction says it will not work on.
- The best case is stated in the plan's own evidence: a hand-edited tomli scanner at 881K vs
  mypyc's 1,226K instructions, "the margin is thin". Success at v0.16 means roughly mypyc's speed on
  the package mypyc already ships.

### C3. Interop with the CPython ecosystem

- numpy element loops over typed arrays: works today and is the strongest result I measured
  (VERIFIED, strict abi3 module): 2D stencil on 300x300: CPython loop 36.6 ms, numpy vectorized
  0.65 ms, pycc 0.10 ms (366x and 6x); at 2000x2000 pycc 3.7 ms vs numpy 23.4 ms.
- Whole-array numpy expressions are refused in strict (`a * 2.0`: "Mul is not defined for object
  and float"), and stdlib results are opaque objects that cannot flow into typed positions (re,
  json, datetime, csv, sys.argv probes all refused). Unfinished, fixable with checked conversions.
- C extensions and the stdlib are reachable only through the object path, at interpreter speed.

Fundamental constraints (cannot be engineered away without changing the goal):
1. Own runtime vs CPython objects: a mutable container in a public signature is a copy (aliasing
   breaks) or a second, CPython-backed representation (native speed is lost).
2. Exact semantics tax: bigint promotion, int-vs-float distinction, Unicode `str`, hash and order
   compatibility. Rust speed is reachable only in loops where these can be proved away.
3. Dynamically typed values (`Any`, `object`, open unions, protocols, stdlib objects) gain nothing
   from static compilation.
4. PEP 484 annotations are not sound at run time (int for float, subclasses, `cast`, TypedDict), so
   a compiled module must raise where CPython does not; "exact oracle" holds only for well-typed
   callers.
5. Unmodified packages + all-or-nothing strict requires the whole language.
Self-imposed, changeable: the stable ABI. mypyc's docs: it "uses functions beyond the stable ABI".
The plan sets "at least as fast as mypyc" without mentioning that pycc is limited to abi3 calls.

Merely unfinished: annotation resolution (today by spelling: `match name { "int" => ..., "float"
=> ... }`, crates/pycc_hir/src/func/annotation.rs:233), `Final`/`Literal`/aliases, str methods,
bytes, exception instances, `with`, decorators, lambdas, NamedTuple, dataclass options, builtins.
Each is small; together they are hundreds of pull requests.

## D. The plan (docs/design/typed-code.md, ROADMAP v0.14-v0.17) as a hypothesis

Diagnosis: VERIFIED and good. Instruction counts, 0 of 12 packages, C0003, spelling-based
annotations, opaque `Any`, missing bytes/exceptions/decorators all reproduce. The evidence files
are candid, including results against the project's interest. The decision to stop chasing untyped
library speed is correct.

What I found false or unverifiable:
- False as stated: "Where strict does compile, it wins" (table in C1).
- Misleading baseline: the mypyc comparisons inherited from the README harness (startup included on
  one side only).
- Understated: the missing-feature list. Everyday gaps (lambda values, zip, type(), with, int for
  float) hit before the listed "three structural limits" in ordinary programs; the 12-package
  sample hides them because packages fail earlier on annotations.
- Unverifiable here: prototype savings (R1-R3, C3-C7), "about 280 of 587".

Milestones and acceptance criteria:
- v0.14 (loops nearer Rust) is first because it is easy to write as cards, not because it matters
  most. It polishes six microbenchmarks that are already 1.0-2.8x from Rust while the stated primary
  artifact cannot take a `list` argument. Nothing a user can do changes when sieve goes from 2.5x to
  1.8x. Keep P0 and C3/C4 (kernel path), defer the rest.
- v0.15 (harness, all-pass diagnostics, annotation resolver, small gaps) is the right first
  milestone. Its metric is weak: a diagnostic count behind a first-failing-pass front end is
  non-monotonic (the plan admits the count goes up after T2) and gameable. Count functions that
  compile with native types and suites that pass instead.
- v0.16 accept 2 (tomli at least as fast as mypyc) is the wrong flagship: parity with an incumbent,
  under abi3, on str/dict/Any code where I measured pycc behind mypyc.
- v0.17 (6 of 12 unmodified packages) is binary and will sit at 0 for most of the work.
- Missing criteria: in-process kernel benchmarks against mypyc and Numba; boundary conversion cost;
  code size (the evidence reports 783 KB vs mypyc's 191 KB of .text for tomli); a written supported
  subset (today the subset is defined by 563 `C0001` sites); a decision on what happens to the six
  build configurations.

Central design choices:
- `Any`/`object` (D1): in `--ext` it has to be a counted CPython object with a checked conversion
  that raises TypeError when it flows into a typed position (mypyc's rule), plus isinstance
  narrowing. A compile error there would keep every `Any`-using package from building. In a native
  build without CPython it should stay refused. This is the existing non-strict object path under a
  new name, so D1 really means "merge strict and non-strict", which the plan does not say.
- Unions (D2): a tagged native sum for closed unions of native types, replacing today's special
  cases (`Optional` with restricted inners, the NaN-boxed `int | float`, per-container
  admissibility predicates in crates/pycc_hir/src/container.rs:358). Values are not self-describing
  today (the element kind lives on the container: LIST_KIND_* in crates/pycc_rt/src/list.rs:36), so
  this touches Ty, HIR, MIR, every container and every runtime entry. It is the largest item in the
  plan and is sized "L" like `bytes`.
- Containers at the boundary (D3): copy-in for parameters proved read-only and non-escaping is the
  cheap first step and covers most kernels, but the copy costs about what mypyc's whole loop costs
  (dot over 1e6 floats: 5 ms in mypyc). The alias-correct general answer is a CPython-backed
  representation with one abi3 call per element, slower than mypyc's macros. The place pycc wins is
  buffers; the plan should say "use buffers for bulk data" and make `array`/`memoryview`/ndarray
  first-class instead.
- Stdlib types (D4): only typeshed scales; a hand table (crates/pycc_std is 943 lines) does not.
  Reading typeshed needs overloads, bounded TypeVars, protocols, i.e. most of a real type checker.
  The plan never considers reusing an existing checker (mypy's output, or the Rust checkers ty and
  pyrefly) instead of growing its own.

Plan shape: the small cards (P0, R1-R3, C1-C4, T1, T2, A2-A5, M1-M3) are well specified, table-
driven and oracle-tested; a cheaper model can do them. The stop rule and "never trade semantics
for speed" are good controls. But the plan is precise where the problem is easy and empty where it
is hard: 8 of 30 cards are "DESIGN FIRST" and they carry v0.16 and v0.17 entirely, so those
milestones are aspirations, not plans. C5-C7 and F1 (loop versioning under overflow guards) are
exactly where a cheap model writes miscompiles that example-based oracle tests do not catch; route
them through the fuzzer or a stronger model.

## E. The codebase as an engineering asset

Size (VERIFIED): 1,543 Rust files, 542k lines; non-test about 263k (187k code, 66k comment lines),
tests about 280k; 19.6k lines of C. Written in about five weeks of activity on top of a
predecessor repository.

Strengths:
- Test culture: 10,460 `#[test]`s; about 3,400 end-to-end tests that compare against CPython, leak
  probes, a differential fuzzer, four-platform CI, a benchmark workflow with competitors.
- Correctness where it compiles (my semantic checks all matched).
- Fast builds (0.2-1.0 s per benchmark program), good diagnostics with spans, table-driven builtin
  methods (adding a `str` method touches about four files).
- Honest documents: unmet accepts are recorded, deviations are listed.

Weaknesses:
- Capability by whitelist, not by mechanism: 563 `"C0001"` sites; separate admissibility predicates
  per container and position; annotations matched by spelling with no binding table; no uniform
  value representation. 263k lines of compiler accept 6 of 50 ordinary typed programs.
- Six configurations (native pure, native embedded, ext) x (strict, non-strict) plus profile and
  regions. The plan freezes the non-strict half as "regression gates" while proposing to change
  value representations under it. That is the most expensive option available.
- Unit tests in the crates often restate the implementation: in a random sample of 14, about 5
  hand-build HIR/MIR or exist to "cover this arm", one for a state that "cannot arise from any real
  program". 878 occurrences of refusal strings in 231 test files pin today's refusals; every feature
  card must rewrite some.
- Comments: 25% of non-test lines, many narrating history; 5,630 comment lines cite issue or
  decision ids (D-nnn, #nnn, PR-nn) and `docs/decisions`, TYPE_SYSTEM.md, DELIVERY_PLAN.md do not
  exist in this repository (0 files; 129 references to the two documents).
- Maintainability by one person: not by reading. It is maintainable only by agents driven by the
  test suite, which works for adding cases and is weak for the representation changes D1-D3 need.

## F. Verdict

Continue, with a different goal and plan. Do not continue as planned, and do not stop.

Goal: statically typeable Python programs and kernels with exact CPython results; drop "unmodified
PyPI packages build strict" and "tomli at least as fast as mypyc" as targets.

Plan changes, in order:
1. T1/T2 first, but measure my kind of corpus too: everyday typed programs and kernels written for
   the compiler, counted per function with suites passing; add in-process kernel benchmarks against
   mypyc (and Numba where it installs). Fix the README comparison method.
2. Front end: the annotation resolver (A1) and the everyday gaps (lambda values, zip/list/type/
   round, `with`, exception instances, bytes, dataclass options, int accepted for float via the
   existing `int | float` representation). This is where cheap cards pay.
3. The kernel boundary: buffers and ndarrays first-class, copy-in/copy-out for read-only
   containers, `T | None` and tuples in signatures. Then the tagged-union design as its own project
   with a stronger model.
4. Decide the non-strict/profile/regions half explicitly: merge it into strict as the checked
   object path for `Any`, or delete it. Not "frozen gate".
5. v0.14's micro-optimizations only where a kernel benchmark needs them (C3, C4, P0).

Confidence: about 85% that the diagnosis is right; about 75% that v0.16/v0.17 as written will not
be met in a form that gives anyone a reason to choose pycc over mypyc; about 70% that the narrower
goal is reachable and distinctive.

What would change my mind:
1. A throwaway prototype of D1+D3 that builds unmodified tomli strict and beats mypyc in-process by
   1.5x or more in wall time on both architectures. Then the library goal deserves its milestones.
2. The kernel advantage failing to hold on a wider, in-process benchmark set against mypyc and
   Numba (if pycc is not clearly ahead there, there is no niche left and stopping is right).
3. Cheap-model cards lifting my 50-program probe set from 6 to 35+ within a few weeks without a rise
   in wrong-output bugs. That would validate the plan's shape for breadth work; the opposite (slow
   progress, or miscompiles like the 27_tree one) would say the whitelist architecture has to be
   reworked before more cards are spent on it.
