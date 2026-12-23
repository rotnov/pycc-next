# Typed code: the plan

Status: **not adopted** (2026-12-23). Written on 2026-12-22 as the plan for v0.14-v0.17, then
assessed independently ([independent-assessment](evidence/independent-assessment.md)) and
dropped when development stopped ([why](README.md)). Nothing below is implemented and none
of it is a work queue. Kept because the assessment refers to it and because its cards say
what each measured defect would take to fix.

## 1. Direction

pycc-next compiles **typed** Python: annotations give native representations, and a
type mismatch is a compile error. From v0.14 on, the project works on that and nothing
else.

Closed, on purpose: making untyped library code (pydantic, mistune, pystache) faster than
CPython. Four releases (v0.10-v0.13) missed their targets there, and the measured reason
is structural ([compile-little](../design/compile-little.md), section 1): without types the compiled
code makes the same C-API calls as the interpreter. The profile build and the regions stay
as they are and must not get slower (they are regression gates in `bench.yml`), but no
task below works on them, and the unmet v0.13 accepts for pydantic's import and pypng's
PngSuite read are dropped, not carried over.

## 2. What was measured (2026-12-22, main 7714b9b, x86_64)

Four investigations, each with its method, numbers and prototypes, are in
[`typed-code/evidence/`](evidence/); their scripts and prototype diffs are in
[`prototypes/`](prototypes/). Local CPython was 3.15.0b4; `Ir` is
callgrind's instruction count. Summary:

1. **Strict mode compiles no real typed package.**
   ([strict-coverage](evidence/strict-coverage.md)) Of 12 annotated pure-Python
   packages from PyPI (tomli, tomli_w, packaging, idna, h11, humanize, iniconfig,
   markupsafe, itsdangerous, semver, wcwidth, pathspec), 0 build with strict `--ext`;
   55 of 160 modules build, all of them `__init__`, version or data-table modules. None
   of the 587 first-pass diagnostics is an error `mypy --strict` also reports. The
   benchmark programs and the 200-solution corpus (191 pass strict) do not predict this:
   they are scripts over `int`, `list` and `str`, not libraries.
2. **Where strict does compile, it wins.**
   ([tomli-vs-mypyc](evidence/tomli-vs-mypyc.md), section 2) tomli's scanner
   with `Any` removed runs 881K Ir per call built strict, against mypyc's 1,226K and
   CPython's 2,796K.
3. **The gap to Rust on the benchmark programs has a few concrete causes**, most of them
   small and prototyped ([rust-gap-int](evidence/rust-gap-int.md),
   [rust-gap-float-numpy](evidence/rust-gap-float-numpy.md)). Process startup
   is not one of them (0.49M Ir against Rust's 0.43M).

   | program | pycc Ir | Rust Ir | main cause | measured on a prototype |
   |---|---|---|---|---|
   | collections_bfs | 1950M | 550M | runtime: `counts[d] += 1` is 299 Ir, deque and `[x] * n` slow paths | 920M with three runtime-only changes |
   | sieve | 594M | 165M | loop-carried tagged `int` in a `while`, index normalisation | 257M (by injected facts) |
   | fib(32) | 141M | 70M | Rust's accumulator loop (half the calls); tag tests | 99M Ir, no wall-time change |
   | nbody | 644M | 295M | `d2 ** 0.5` must equal glibc `pow` bit for bit; `math.sqrt` is an out-of-line call | 440M |
   | spectral_norm | 245M | 106M | an int expression is retagged, then untagged, before `int -> float` | 155M |
   | mandelbrot | 335M | 221M | none that costs time (33.6 ms against 33.3 ms) | - |
   | stencil2d kernel | 166M | 47M | byte-stride addressing defeats the loop vectorizer | 47M |
   | prefix_sum_np kernel | 480M | ~83M | tagged `int` accumulators over int64 data | not prototyped |

4. **The three structural limits of strict mode** (each blocks all 12 packages):
   - the strict `--ext` boundary carries no `list`/`dict`/`set`/`T | None`/union in a
     public signature (C0003): 365 of 729 public functions have one;
   - annotations are resolved by spelling: only bare names work, so `t.Any`,
     `re.Match[str]`, module-level aliases, `Final`, `Literal` and names imported under
     `if TYPE_CHECKING:` all fail (about 280 of the 587 diagnostics);
   - `Any`/`object` is opaque and there is no general union: a standard-library result
     cannot flow into a `str` or `int`, `X | Y` is refused, `Optional` does not work inside
     tuples, dicts or attributes.

   Also missing: `bytes`, user exception instances (`__init__`, `__str__`, `except E as
   e`), most decorators, about 40 `str` methods and builtins.

## 3. How to work a task

These rules are for whoever implements a card, human or agent. `AGENTS.md` still applies.

1. **One card, one pull request**, from its own branch off the latest `main`. Cards marked
   *series* are several pull requests citing the same card.
2. **Read first:** the card, the evidence section it names, and the files it lists. The
   evidence gives the per-instruction listing and, where one exists, the prototype diff.
   File and function names were correct at 7714b9b; if a name moved, find it with `grep`,
   do not guess.
3. **Test first.** Every card names its tests. Behaviour tests are oracle tests (skill
   `oracle-test`): the compiled program prints what CPython 3.15 prints, native and
   `--ext`. Write them, see them fail or pass for the right reason, then change the
   compiler.
4. **Measure before and after** every performance card, with instruction counts
   (skill `bench`, step 7): `valgrind --tool=callgrind` on the benchmark binary built by
   `bench/run.py --build-only`. Put both numbers in the pull request. Wall time on a
   shared machine is not evidence.
5. **Stop rule.** If the measured saving is under half of the card's estimate, or a
   soundness condition on the card turns out false, stop: do not iterate on variants.
   Write what you measured on the card (section 7 of this file, in the same branch) and
   open the pull request as a report. A card whose estimate says "inference" is exempt
   from the half rule but not from reporting.
6. **Never trade semantics for speed.** Bigint promotion on overflow, `IndexError`,
   `ZeroDivisionError`, exception text and aliasing of mutable objects stay exactly as
   CPython's. A card's "Sound because" paragraph is the argument a reviewer checks; if
   your change needs a different argument, write it in the pull request.
7. **Mark the card** done in the status table (section 5) in the same pull request, with
   the measured numbers.
8. Cards marked **DESIGN FIRST** are not implementation tasks. Their deliverable is a
   design file under `docs/design/` that ends in new cards of size S or M with the same
   fields as the cards here. They need a model or a person able to weigh the alternatives;
   do not start coding them from the summary here.

Sizes: **S** one file or one function, under a day; **M** a few files, a few days;
**L** crosses crates or changes a representation.

## 4. Milestones

| milestone | theme | accept (short; the full text is in the roadmap) |
|---|---|---|
| v0.14 | Typed loops near Rust | the five slow benchmark programs within the ratios of section 6.1 |
| v0.15 | See the whole problem; annotations resolve | package harness in CI; first-pass diagnostics down 40% from its baseline |
| v0.16 | Objects, unions and the boundary | iniconfig, tomli and tomli_w build strict and pass their suites; tomli at least as fast as mypyc |
| v0.17 | Everyday typed Python | 6 of the 12 packages build strict and pass their suites |

v0.14 and v0.15 do not depend on each other and can run in parallel on separate branches.
v0.16 needs v0.15's harness (T1), collected diagnostics (T2) and resolver (A1).

## 5. Status

| card | title | size | needs | status |
|---|---|---|---|---|
| P0 | Instruction counts in `bench/run.py` | S | - | open |
| R1 | `dict[int, int]` `+=` fast path | S | - | open |
| R2 | `[x] * n` without per-element retain | S | - | open |
| R3 | deque `append`/`popleft` fast paths | S | - | open |
| C1 | List index: unsigned test first | S | - | open |
| C2 | Int expression straight to `float` | S | - | open |
| C3 | ndarray element addressing by element stride | S-M | - | open |
| C4 | `math.sqrt` inline; nbody twin like for like | S-M | - | open |
| C5 | `range` loop versioning with a run-time step | S-M | - | open |
| C6 | Counted `while` loop versioning | M | C5 | open |
| C7 | Smallint parameter clone, `%` range rule | M | C6 | open |
| T1 | Typed-package harness and probe suite | M | - | open |
| T2 | Diagnostics from every pass that can run | M | T1 | open |
| A1 | Annotation resolver | L, DESIGN FIRST | T1 | open |
| A2 | `Final`, `Final[T]` | S | - | open |
| A3 | `Literal[...]` as its base type | S | - | open |
| A4 | `NoReturn`, `Never`, `@overload`, `TypeGuard` | S, series | - | open |
| A5 | `@dataclass` options | S-M | - | open |
| M1 | Missing `str` methods | S, series | - | open |
| M2 | Missing builtins and number methods | S, series | - | open |
| M3 | Three small defects | S, series | - | open |
| D1 | `Any`/`object` as a usable boxed value | L, DESIGN FIRST | T2 | open |
| D2 | General unions; `Optional` everywhere | L, DESIGN FIRST | D1 | open |
| D3 | Containers across the strict `--ext` boundary | L, DESIGN FIRST | D1 | open |
| D4 | Typed results from the standard library | L, DESIGN FIRST | D1 | open |
| E1 | User exception instances | L, DESIGN FIRST | D1 | open |
| E2 | `bytes` and `bytearray` | L, series | D3 | open |
| E3 | Decorators, `NamedTuple`, `with`, local imports | M, series | A1 | open |
| F1 | `i64`-carried `int` locals | L, DESIGN FIRST | C6 | open |
| F2 | Call overhead in strict bodies | M, DESIGN FIRST | - | open |

## 6. Accept criteria

### 6.1 v0.14

Published numbers come from `bench.yml` (run 43418938409 is the baseline: fib 1.90x,
mandelbrot 1.02x, nbody 2.05x, sieve 2.49x, spectral_norm 1.43x, collections_bfs 2.81x
slower than Rust on x86_64). Accept, on both runners:

1. collections_bfs at most 1.8x slower than Rust, sieve at most 1.8x, nbody at most 1.4x,
   spectral_norm at most 1.2x; stencil2d's kernel at most 1.2x.
2. fib and mandelbrot no slower relative to Rust than in the baseline run.
3. No benchmark program, and none of the five packages' workloads, slower relative to
   CPython than at v0.13.0 (outside the runs' spread).

fib and prefix_sum_np are not expected to move in v0.14: fib needs F1 (section 7, card F1,
and [rust-gap-int](evidence/rust-gap-int.md) section 3), prefix_sum_np needs F1
too.

### 6.2 v0.15

1. `bench/typed_packages.py` runs in CI on every pull request that touches compiler code
   and publishes, per package: modules built, diagnostics by code, and the probe suite's
   pass count. A pull request that raises a package's diagnostic count fails.
2. Against the baseline recorded when T2 merges (T2 reveals the hidden layers, so the
   count goes **up** at that point): at least 40% fewer diagnostics in total, and no
   diagnostic left from causes 2, 3, 6, 8, 9, 11 of
   [strict-coverage](evidence/strict-coverage.md) section 3.
3. Method probes: at least 135 of 153 pass (110 today). Feature probes: at least 30 of 85
   build strict `--ext` (18 today).

### 6.3 v0.16

1. iniconfig, tomli and tomli_w build with strict `--ext` from unmodified sources and pass
   their own test suites against the build.
2. tomli's `loads` built strict is at least as fast as mypyc's build in `bench.yml` on
   both runners (v0.13: mypyc 1.33x / 1.35x faster than the profile build).
3. `docs/DEVIATIONS.md` lists every place a checked cast raises where CPython would not.

### 6.4 v0.17

6 of the 12 packages build strict from unmodified sources and pass their suites. Which
six is decided by the harness; humanize is the expected fourth.

## 7. Cards

Each card: **Why** (with the evidence section), **Change**, **Sound because**, **Tests**,
**Measure**. Evidence files are referred to by name: *int* =
[rust-gap-int](evidence/rust-gap-int.md), *float* =
[rust-gap-float-numpy](evidence/rust-gap-float-numpy.md), *tomli* =
[tomli-vs-mypyc](evidence/tomli-vs-mypyc.md), *strict* =
[strict-coverage](evidence/strict-coverage.md).

### P0. Instruction counts in `bench/run.py` (S)

- **Why:** every performance card is judged by `Ir`, and today each measurement is a
  hand-typed valgrind command.
- **Change:** `bench/run.py --callgrind [names]`: after building, run each program's pycc
  binary and Rust twin once under `valgrind --tool=callgrind` and print a table
  `program | pycc Ir | Rust Ir | ratio`; `--json` includes it. No timing in this mode.
  Skip with a clear message when valgrind is missing. The numpy programs embed CPython:
  report their kernel functions only (`pyfn_relax`, `pyfn_prefix_sums`,
  `pyfn_running_max`) from `callgrind_annotate`, as *float* section 0 does.
- **Tests:** a unit test of the table and JSON formatting with canned callgrind output.
- **Measure:** the table reproduces section 2's numbers within 3%.

### R1. `dict[int, int]` `+=` fast path (S)

- **Why:** *int* B1. `counts[d] += 1` costs 299 Ir in `pycc_rt_dict_add_int`: 83 to hash a
  smallint, 50 in a non-inlined probe, 61 for the add through `i128`, 42 for a keep-alive
  pair only a `defaultdict` factory needs.
- **Change:** `crates/pycc_rt/src/dict.rs`, `pycc_rt_dict_add_int`. Prototype:
  `prototypes/rust-gap-int/proto_rt_dict.diff`. Before the existing body, when
  `key_kind == LIST_KIND_INT`, `key` and `n` are smallint words and the table is not
  empty: hash inline (`v = key >> 1`; in `-(2^61-1) < v < 2^61-1` the hash is `v`, or `-2`
  for `v == -1`); probe with a new `#[inline(always)] Table::find_word(key, hash)` that
  matches on `hash == h && k == key` only; if found and the stored value is a smallint,
  `checked_add(n - 1)` on the words and store. Everything else (miss, bigint, bool-marker
  key, overflow, out-of-range key) falls through to the old body, moved to
  `#[inline(never)] dict_add_int_slow`.
- **Sound because:** the fast path runs no user code, so nothing can free the dict;
  word-equal ints are equal; a miss by word identity only selects the slow path; overflow
  takes the slow path, which makes the bigint.
- **Tests:** oracle test for `Counter` and `dict` `+=` with keys `-1`, `-2`, `True` mixed
  with `1`, `2**61 - 1`, `2**61`, a bigint key, a value crossing `2**62`, a missing key on
  a plain `dict` (`KeyError`) and on `defaultdict(int)`.
- **Measure:** collections_bfs 1950M -> about 1340M Ir (verified on the prototype).

### R2. `[x] * n` without per-element retain (S)

- **Why:** *int* B2. `pycc_rt_list_repeat` calls `rc::retain_word` once per result
  element: 33 Ir per element for `[-1] * n`.
- **Change:** `crates/pycc_rt/src/list.rs`, `pycc_rt_list_repeat`. Prototype:
  `proto_rt_list.diff`. Retain each **source** word that owns a reference `count` times,
  instead of walking the result; skip entirely when no source word owns one.
- **Sound because:** the result holds each source word exactly `count` times; a smallint
  or bool word owns nothing.
- **Tests:** `[10**30] * 3` then dropping the lists under the leak counters, `[x] * 0`,
  `[1, 2] * n`, a list of lists.
- **Measure:** collections_bfs about -85M Ir.

### R3. deque `append`/`popleft` fast paths (S)

- **Why:** *int* B3. 64 and 44 Ir per operation, with guards that are separate calls.
- **Change:** `crates/pycc_rt/src/list/deque.rs`. `require_deque` becomes
  `#[inline(always)]` with its raising part in a `#[cold] #[inline(never)]` function;
  `append` gets a first-line fast path `maxlen < 0 && head + len < cap`, the rest moves to
  `#[inline(never)] append_slow`; `#[inline(always)]` on `take_front`.
- **Sound because:** pure restructuring; the same conditions select the same code.
- **Tests:** the existing deque tests plus `maxlen=0`, `maxlen=k` rollover, `popleft` on an
  empty deque.
- **Measure:** `pycc_rt_list_append` 193.5M -> about 87M, `pycc_rt_deque_popleft` 132M ->
  about 69M. With R1 and R2: collections_bfs about 920M Ir (verified together).

### C1. List index: unsigned test first (S)

- **Why:** *int* G1. Every `xs[i]` normalises a negative index (4 Ir) before the bounds
  test, though the index is almost never negative.
- **Change:** `crates/pycc_codegen/src/list.rs`, `resolve_index` (same pattern in
  `tuple_index.rs`). Emit `if index <u len -> ok(index)`, else a cold block
  `from_end = index + len; if from_end <u len -> ok(from_end) else IndexError`. **Gate:**
  when `rt.int_ranges` proves `index >= 0`, emit only the unsigned test, no second block
  and no phi; the ungated form measured +1 Ir per iteration in loops `for_range_fast`
  already versions (`prototypes/rust-gap-int/sieve_lit.py`: 170.4M -> 190.4M).
- **Sound because:** `index <u len` is `0 <= index < len`; `len < 2^63`, so `index + len`
  cannot wrap for a negative index and fails the test for `index >= len`. Same result and
  same `IndexError` for every index.
- **Tests:** oracle test indexing with `-1`, `-len`, `-len - 1`, `len`, `len - 1`, on
  list, tuple and `list[bool]`, reads and stores.
- **Measure:** sieve 594M -> about 507M; collections_bfs about -51M; `sieve_lit.py` must
  not get slower.

### C2. Int expression straight to `float` (S)

- **Why:** *float* S1. In `1.0 / ((i + j) * (i + j + 1) // 2 + i + 1)` the int tree is
  retagged with a 63-bit overflow test, joined with the bigint path, tag-tested and
  untagged, only to be converted to `float`: 17 Ir where Rust spends 4.
- **Change:** `crates/pycc_codegen/src/int_tree.rs`: add
  `pub(crate) fn emit_float(...) -> FloatValue` sharing `emit`'s leaf reads and its
  `fast`/`slow`. Fast block: branch on the accumulated overflow flag only (no retag),
  `sitofp raw`. Slow block: `slow(...)` word ->
  `int_fast::emit_int_to_float_guarded(word)`, then release the owned word. Join with a
  phi of two `f64`. In `crates/pycc_codegen/src/expr/arith_expr.rs`, `Ty::Float` arm: when
  an operand satisfies `int_tree::applies`, call `emit_float` instead of `emit_expr` +
  `float_fast::operand`; make sure the operand is not also emitted by the generic path
  (today `l` and `r` are emitted before the `match ty`).
- **Sound because:** on the fast path `raw` is the exact value (no `i64` overflow), and
  `sitofp` of an `i64` is correctly rounded, which is what CPython's `float(int)` does
  below `2^63`. Values in `[2^62, 2^63)` today detour through a bigint and give the same
  double. An `i64` overflow still takes the unchanged slow path.
- **Tests:** oracle test printing `1.0 / expr` and `expr * 0.5` with leaves around
  `2**31`, `2**61`, `2**62`, `2**63` and bigints, negative leaves with `//` and `%`.
- **Measure:** spectral_norm 245M -> about 155M Ir (verified on edited IR).

### C3. ndarray element addressing by element stride (S-M)

- **Why:** *float* ST1. Element addresses are `i8` GEPs scaled by a run-time byte stride.
  LLVM's vectorizer versions the loop on "stride == 1", which is never true for a stride
  in bytes, so the scalar loop always runs.
- **Change:** `crates/pycc_codegen/src/ndarray/index.rs`, `element_address`: for a dtype
  whose item size is a power of two, address the last axis as
  `gep <elem type>, row, position * stride_elems`. In
  `crates/pycc_codegen/src/ndarray/mod.rs` (`NdCache`, `write_cache`,
  `refresh_if_stale`): where the header snapshot is taken, store the last-axis stride in
  elements and one `i1` "exact" slot per array (`stride % itemsize == 0`);
  `element_address` branches on that loop-invariant flag to today's byte form when false.
  Keep the `!tbaa` tag and `align 1`. Prototype of the IR rewrite:
  `prototypes/rust-gap-float/ndgep.py` (it assumes exact strides; the guard is new work).
- **Sound because:** when the stride is a multiple of the item size the two address
  computations are equal, including negative strides (arithmetic shift); otherwise the old
  form runs. Bounds checks, negative-index wrap, the writeable check and `IndexError` are
  untouched.
- **Tests:** oracle tests on contiguous arrays, `a[::2]`, `a[::-1]`, `a.T`, a float64
  field of a packed structured array
  (`np.zeros(5, dtype=[('p', 'u1'), ('x', '<f8')])['x']`, stride 9: the inexact path), and
  unchanged `IndexError` text; a codegen test that `relax`'s loop contains `addpd`.
- **Measure:** `pyfn_relax` 166M -> about 47M Ir (verified on the unguarded prototype).

### C4. `math.sqrt` inline; nbody twin like for like (S-M)

- **Why:** *float* N1. `d2 ** 0.5` must return what glibc's `pow` returns, which differs
  from `sqrt` in the last bit for some inputs; pycc proves equality per call (25 Ir) and
  falls back to `pow` 12% of the time. That is correct and stays. The defect is that
  `math.sqrt(d2)`, the like-for-like spelling of the Rust twin's `d2.sqrt()`, compiles to
  an out-of-line call plus an exception test, and the call makes `borrowed_locals` give
  up, adding refcount traffic.
- **Change:**
  1. `crates/pycc_codegen/src/float_fast.rs`: `emit_math_sqrt(x)`: `fcmp olt x, 0.0` ->
     cold block calling `pycc_rt_math_sqrt(x)` (which raises CPython's `ValueError`) and
     jumping to the exception target, shaped like the existing `pow_half_raise` path;
     otherwise `llvm.sqrt.f64` (declared in `rt_fns/declare.rs`). `math.fabs` and
     `math.copysign` the same way with no guard.
  2. `crates/pycc_codegen/src/rt_call.rs`, `emit_rt_call`: dispatch those symbols to it
     before the generic path; `crates/pycc_codegen/src/exception.rs`,
     `expression_can_set_exception`: `false` for them.
  3. `crates/pycc_codegen/src/borrowed_locals.rs`: admit a runtime call whose symbol is
     one of `crates/pycc_hir/src/builtins/math.rs::float_math`'s and whose arguments are
     all `float`/`int`/`bool`.
  4. `bench/py/nbody.py`: `import math`, `math.sqrt(d2)` in `advance` and `energy`, so
     both twins compute the same function. Say so in the pull request and in the
     CHANGELOG: the row's meaning changes.
- **Sound because:** for every non-negative, NaN, `+inf` or `-0.0` argument CPython's
  `math.sqrt` is the correctly rounded square root and raises nothing (`olt` is false for
  NaN and `-0.0`); negative arguments take the runtime, which raises. Those math functions
  take and return `f64` and run no Python code, so they cannot remove a list element.
- **Tests:** oracle test: `math.sqrt` of `0.0`, `-0.0`, `4.0`, `1e-320`, `inf`, `nan`,
  `-1.0` (`ValueError` text), `-inf`, an `int`, a bigint above `1e308` (`OverflowError`);
  a codegen test that nbody's inner loop has no `pycc_rt_math_sqrt` call and no refcount
  increment.
- **Measure:** nbody 644M -> about 425-440M Ir (440M verified with the proof branch
  forced; the `math.sqrt` path was verified at 505M before step 3).

### C5. `range` loop versioning with a run-time step (S-M)

- **Why:** *int* S1, part 1. `for_range_fast` counts with a raw `i64` only for a literal
  step; `for j in range(i * i, limit + 1, i)`, the idiomatic sieve, costs 52 Ir per
  iteration (`prototypes/rust-gap-int/sieve_range.py`: 1224M Ir), against 8 with a literal
  step.
- **Change:** `crates/pycc_codegen/src/for_range_fast.rs` and its caller
  `stmt/range_loop.rs` (`emit_for_range_stmt`): `versionable_step` returns `Literal(k)` or
  `Dynamic`. For `Dynamic`, extend the run-time guard (`bounds_are_small`) with "the step
  word is a smallint and `1 <= step_raw <= MAX_STEP`"; `emit` takes the step as an
  `IntValue`. Zero and negative dynamic steps keep the generic loop.
- **Sound because:** under the guard `i + step_raw` cannot overflow, for the reason the
  literal case already relies on (`|i| < 2^62`, `step <= MAX_STEP`); every other case runs
  today's code, including `ValueError` for a zero step.
- **Tests:** oracle test over steps `1`, `7`, `2**40`, `2**40 + 1`, `-3`, `0`
  (`ValueError`), a bigint step, bounds at `2**62 - 1`, the step rebound in the body.
- **Measure:** `sieve_range.py` 1224M -> under 350M Ir.

### C6. Counted `while` loop versioning (M)

- **Why:** *int* S1, part 2. sieve's `while j <= limit: ...; j += i` is 23 Ir per
  iteration against Rust's 6: LLVM cannot keep `j` a smallint because every arithmetic
  slow path joins back into the loop.
- **Change:** `crates/pycc_codegen/src/stmt/range_loop.rs`, `emit_while_stmt`: recognise
  `MirStmt::While { test: v <op> bound, body }`, `op` in `<`, `<=`, where (a) `v` is an
  `int` function local in an `alloca`, not borrowed (the test
  `for_range_fast::hoist_release` uses); (b) the last top-level statement of `body` is
  `v = v + step` and it is the only binding of `v` in `body` (`collect_stmt_bindings`);
  (c) `bound` and `step` are each an `IntLiteral` or an `int` function local that `body`
  does not bind; (d) `body` has no `continue` for this loop, passes
  `for_range_fast::is_flat`, and the loop has no `else`. Guard, once before the loop: `v`,
  `bound`, `step` are smallints, `step_raw >= 1`, `bound_raw + step_raw <= 2^62 - 1`.
  Under it, run the body with `v` as a raw `i64` phi, handing the body `(i << 1) | 1` as
  `for_range_fast::emit` does; on normal exit store the tagged final value (a `while`
  leaves the first failing value in `v`). Guard false: today's loop.
- **Sound because:** under the guard every value `v` takes is at most `bound + step`,
  hence a smallint, so no slow path can be needed for `v`; `bound` and `step` cannot
  change. The body is otherwise the same code.
- **Tests:** oracle tests, native and `--ext`: value of `v` after the loop for `<` and
  `<=`; `break`; zero iterations; `bound` or `step` at `2**62 - 1`; a bigint `bound`;
  negative `step` with a `break`; `step` rebound in the body (must not be versioned);
  nested loops.
- **Measure:** sieve about 594M -> 290M Ir (with C1: about 260M).

### C7. Smallint parameter clone, `%` range rule (M)

- **Why:** *int* G3 and B5. A function cannot know its `int` parameter is a smallint, so
  `n`, and values derived from it by `%`, keep tag tests, overflow tests and
  bigint-release tests: about 78M Ir in collections_bfs's loop. On fib it saves 28% Ir but
  no wall time.
- **Change:** `crates/pycc_codegen/src/compile/declare_functions.rs`
  (`declare_user_functions`) and `compile/bodies.rs` (`emit_function_bodies`): for a
  function that has `int` parameters and is self-recursive or contains a loop, emit the
  body twice: `pyfn_f$small` (internal linkage) where each `int` parameter the body never
  rebinds is a range source `[-2^62, 2^62 - 1]` in `IntRanges::locals`, and the generic
  body. `pyfn_f` becomes `if all int params odd -> tail call small else tail call
  generic`, marked `alwaysinline`. Then in `crates/pycc_codegen/src/int_range.rs`,
  `expr_range`: `x % k` where only `k` has a range `[lo, hi]` lies in
  `[min(lo + 1, 0), max(hi - 1, 0)]`.
- **Sound because:** the clone is entered only when the guard holds and the parameters are
  not rebound. For `%`: Python's result takes the divisor's sign and `k == 0` raises
  before a value exists.
- **Tests:** oracle tests calling such functions with smallints, `2**62`, bigints and
  mixed arguments; a property test of the `%` rule against CPython over all sign
  combinations including the range's ends; report `.text` size before and after.
- **Measure:** collections_bfs's BFS phase about -78M Ir; fib 141M -> about 99M Ir. Stop
  if `.text` of any benchmark grows more than 15%.

### T1. Typed-package harness and probe suite (M)

- **Why:** *strict* sections 1-2. There is no measure of strict mode on real typed code,
  so progress cannot be seen and regressions cannot be caught.
- **Change:**
  1. `bench/typed_packages.py`: the 12 packages of *strict* section 2 as a table of
     (name, version, sdist URL, sha256, package directory); download, verify the hash,
     unpack with `tarfile`'s `data` filter (never run a setup script), build
     `pycc build <pkg> --ext --select all -o <out>` from the package's parent directory,
     parse diagnostics, deduplicate by (file, line, column, code, message). Output: a
     table per package (files, modules built, diagnostics by code) and `--json`.
     Starting point: `prototypes/strict/{fetch,run,agg}.py`.
  2. `tests/typed_probes/`: move `prototypes/strict/probes/{p,m,q}/*.py` there (85 feature
     probes, 153 method probes, 24 boundary probes, each `mypy --strict` clean) with a
     runner `bench/typed_probes.py` that builds each and prints pass counts.
  3. `bench/typed_baseline.json`: the counts on `main`. `ci.yml`: a job on compiler
     changes that runs both and fails when a package's diagnostic count rises or a passing
     probe fails; it prints the tables in the job summary.
- **Tests:** unit tests of the diagnostic parser and of the ratchet comparison.
- **Measure:** the harness reproduces 587 diagnostics, 55 of 160 modules, 18 of 85 and
  110 of 153 probes (differences of a few are fine if explained).

### T2. Diagnostics from every pass that can run (M)

- **Why:** *strict* section 0 and limit 7. The front end reports the first failing pass
  only (`src/frontend.rs`, `FrontendFailure::Compile`), so the type checker's refusals are
  hidden behind HIR-lowering errors and every count is a lower bound. Peeling tomli_w by
  hand took 8 rounds.
- **Change:** when HIR lowering fails for some items, mark them poisoned (the mechanism in
  `crates/pycc_hir/src/module/poison.rs`), type-check the items that lowered, and report
  both sets; do not report a diagnostic that only says an item depends on a poisoned one
  more than once per item. Exit status and the "no output is produced" rule do not change.
- **Sound because:** no artifact is produced on any error, so more diagnostics cannot
  change what compiles.
- **Tests:** a `pycc check` test with one module holding a lowering error in one function
  and a type error in another: both reported; a cascade is reported once.
- **Measure:** re-run T1 and record the new baseline in `bench/typed_baseline.json`; v0.15
  accept 2 is defined against it.

### A1. Annotation resolver (L, DESIGN FIRST)

- **Why:** *strict* limit 5; causes 2, 3, 6, 8, 9, 11, 14, 19, 21 of section 3 (about 280
  of 587 diagnostics). Annotations are matched by spelling in
  `crates/pycc_hir/src/func/annotation.rs` (`annotation_to_ty`); only a bare name works.
- **Design question:** one resolution step that maps any annotation expression to a
  canonical type through the module's bindings: qualified names (`typing.Any`, `t.Any`,
  `collections.abc.Sequence`, `re.Match[str]`), module-level aliases in both spellings
  (`Pos = int`, `type Pos = int`) including across modules of the package, names imported
  under `if TYPE_CHECKING:`, string forward references in every position, qualified base
  classes (`class C(enum.Enum)`). Decide where the binding table comes from
  (`crates/pycc_hir/src/import/`, `import/type_alias.rs`), how cycles between modules are
  handled, and what an unresolvable name reports.
- **Deliverable:** `docs/design/annotation-resolver.md` with cards; expected split:
  qualified names; aliases and `TYPE_CHECKING` imports; forward references; qualified
  bases.

### A2. `Final`, `Final[T]` (S)

- **Why:** *strict* cause 8 (21 diagnostics, 4 packages); *tomli* (18).
- **Change:** `annotation_to_ty`: `Final[T]` is `T`; bare `Final` takes the type of the
  assigned value, as an unannotated assignment does. Rebinding a `Final` name is a compile
  error (use the existing rebinding diagnostic; add one if there is none).
- **Tests:** probes `final_*` in the probe suite; `pycc check` test for the rebinding
  error.

### A3. `Literal[...]` as its base type (S)

- **Why:** *strict* cause 9.
- **Change:** `typing.Literal` importable (`crates/pycc_std/src/lib.rs`, checked in
  `crates/pycc_hir/src/import.rs`); `Literal[a, b, ...]` resolves to the common type of
  its members (`str`, `int`, `bool`, or an enum class); mixed kinds wait for D2.
- **Sound because:** the base type holds every value the literal type allows. pycc then
  accepts a call mypy would reject (a non-member value); it never changes what a correct
  program does. Add a row to `docs/DEVIATIONS.md` under strict refusals.
- **Tests:** a probe per kind; mixed kinds report a spanned diagnostic.

### A4. `NoReturn`, `Never`, `@overload`, `TypeGuard` (S, series)

- **Why:** *strict* causes 11 and 21.
- **Change:** `NoReturn`/`Never` as a return annotation: the function's calls end the
  block, as `raise` does. `@overload` definitions are dropped; the implementation that
  follows is the function (an overload with no implementation is a diagnostic).
  `TypeGuard[T]` is `bool` (no narrowing yet).
- **Tests:** a probe each; a function annotated `NoReturn` that returns is a compile
  error.

### A5. `@dataclass` options (S-M)

- **Why:** *strict* cause 16: `kw_only=True`, `slots=True`, `init=False` (bare and
  `frozen=True` work today).
- **Change:** `crates/pycc_hir/src/class/decorators.rs`: accept the three; `slots=True` is
  a no-op for a native class, `kw_only=True` makes every field keyword-only in the
  generated `__init__`, `init=False` generates none. Any other option stays a C0001.
- **Tests:** oracle tests against CPython for construction, `TypeError` text on a
  positional argument to a `kw_only` class, `fields()`/`asdict()`.

### M1. Missing `str` methods (S, series)

- **Why:** *strict* section 4.2: 107 calls of unsupported `str` methods across all 12
  packages.
- **Change:** `crates/pycc_hir/src/builtins/methods.rs` and `crates/pycc_rt/src/str_ops.rs`
  (split the file if it passes 1000 lines): `partition`, `rpartition`, `rsplit`,
  `splitlines(keepends)`, `startswith`/`endswith` with a tuple, `isidentifier`,
  `replace(a, b, count)`, `rjust`/`ljust`/`center` with a fill character, `removeprefix`,
  `removesuffix`, `casefold`, `title`, `capitalize`, `expandtabs`, `isascii`,
  `isprintable`. Four or five methods per pull request. `encode` and `translate` wait for
  E2.
- **Tests:** oracle test per method against CPython on empty, ASCII, non-BMP and
  combining-character inputs, with every argument form; the method probes.

### M2. Missing builtins and number methods (S, series)

- **Why:** *strict* section 4.2.
- **Change:** `min`/`max` with `default=`, `dict.fromkeys`, `pow(int, int[, mod])`,
  `callable`, `print(file=sys.stderr)`, `int.bit_length`, `float.is_integer`,
  `range(n)[i]`, `ascii`. `type()`, `id()`, `iter`/`next`, `open`, `getattr`/`hasattr`
  wait for D1.
- **Tests:** oracle test per item.

### M3. Three small defects (S, series)

- **Why:** *strict* causes 28 and 30, and section 4.2's last paragraph.
- **Change:** (1) a dict display whose values are tuple literals of different lengths is
  refused (T0035) even under an explicit `dict[str, tuple[tuple[int, int], ...]]`
  annotation (`wcwidth/table_overrides.py:10`, `idna/idnadata.py:5`); (2) `@lru_cache` on
  a function returning `tuple[int, ...]` leaks its `_pycc_cache__...: object` slot into a
  T0025 (`wcwidth/_wcwidth.py:80`); (3) a missing `str` method reports T0043 "cannot call a
  method on `str`: it is not a class instance" (`crates/pycc_types/src/class.rs:210`):
  report the method as unsupported, naming it.
- **Tests:** a minimal reproduction each, as a `pycc check` or oracle test.

### D1. `Any`/`object` as a usable boxed value (L, DESIGN FIRST)

- **Why:** *strict* limits 2 and 3; *tomli* section 2 (9 + 7 diagnostics and the
  conclusion). In strict `--ext`, `Any` is accepted as an annotation but supports only
  attribute access, calls, `len`, comparisons and scalar `isinstance`. tomli, tomli_w,
  packaging, itsdangerous and markupsafe are built around explicit `Any`.
- **Design question:** make a value of type `Any`/`object` a counted reference to a
  CPython object with the dynamic operations non-strict mode already lowers
  (`pycc_ext_obj_*`): iteration, subscripting, calls, arithmetic, storage in containers
  and tuples. Decide: (a) what happens when it flows into a typed position (a checked
  conversion that raises `TypeError`, as mypyc does, or a compile error requiring a cast or
  an `isinstance` test); (b) `isinstance` narrowing to `list`, `dict`, `str`, `int` and
  classes; (c) what native (non-`--ext`) strict does, which has no CPython (today T0002);
  (d) which containers can hold it and in which representation (this decides D3).
- **Deliverable:** `docs/design/typed-objects.md` with cards and the rows for
  `docs/DEVIATIONS.md`.

### D2. General unions; `Optional` everywhere (L, DESIGN FIRST)

- **Why:** *strict* limit 4; causes 1 and 5 (115 first-pass diagnostics; unions in
  signatures of all 12 packages). `crates/pycc_hir/src/func/union.rs` (`general_union`,
  `optional_of`) knows `T | None` for some `T` and `int | float`.
- **Design question:** a tagged sum type through `Ty`, HIR, MIR and codegen, with
  `isinstance`/`is None` narrowing; or, after D1, a union as a boxed object narrowed on
  use. Measure both on tomli's `str | None` and `datetime | date` sites before choosing.
  `Optional` inside tuples, dict values and attributes must come out of the same design,
  not a special case.
- **Deliverable:** a section of `docs/design/typed-objects.md`, or its own file, with
  cards.

### D3. Containers across the strict `--ext` boundary (L, DESIGN FIRST)

- **Why:** *strict* limit 1: C0003 on 365 of 729 public functions
  (`src/ext_build/carrier.rs`, `capability_gap`, `boundary_carrier`, `carries_param`).
- **Design question:** how a public function takes and returns `list[T]`, `dict[K, V]`,
  `set[T]`, tuples and optionals. The options, with the fact that rules each in or out:
  1. copy in, copy out: simple, but a function that mutates its argument
     (`def f(xs: list[int]) -> None: xs.append(1)`) must change the caller's list, so a
     copy is only sound for parameters the function provably neither mutates nor lets
     escape;
  2. a parameter is the CPython object itself, with typed element access (checked unbox
     on read), as mypyc does: sound and alias-preserving, slower per element than a
     native list, and it needs a second representation of each container in codegen;
  3. both, chosen per parameter by an escape and mutation analysis.
  Decide with a measurement on tomli's scanner (*tomli* section 2: the native
  representation is 28% ahead of mypyc there, with the `str` argument converted on
  entry) and on a function that builds and returns a large `dict`.
- **Deliverable:** `docs/design/ext-boundary.md` with cards.

### D4. Typed results from the standard library (L, DESIGN FIRST)

- **Why:** *strict* limit 2: every stdlib call returns `object`; `re` is used by 7 of 12
  packages, `collections.abc` by 11.
- **Design question:** after D1 a stdlib result is usable as an object. What is missing is
  its type. Options: a hand-written signature table per module (`crates/pycc_std`, 943
  lines today); reading typeshed stubs at build time; or the declared type at the use site
  plus a checked conversion. Start from the modules the 12 packages use most: `re`,
  `collections.abc`, `datetime`, `functools`, `os`/`pathlib`.
- **Deliverable:** a design file with cards, the first of them `re`.

### E1. User exception instances (L, DESIGN FIRST)

- **Why:** *strict* limit 6: 40 exception classes in 7 packages, 18 with methods; 64
  `except ... as e`. A user exception class cannot have `__init__`, `__str__` or
  attributes or be bound with `as` (`crates/pycc_types/src/exception.rs:88,867`,
  `crates/pycc_hir/src/class/exception_dunders.rs:128`).
- **Design question:** an exception as an instance of a native class that the unwinder
  carries, with `args`, `__str__`, chaining and, in `--ext`, conversion to a CPython
  exception object at the boundary with the right class identity for the caller's
  `except`.
- **Deliverable:** a design file with cards.

### E2. `bytes` and `bytearray` (L, series)

- **Why:** *strict* limit 8: 119 signatures in 7 packages; `str.encode`/`bytes.decode` are
  46 of the 107 unsupported method calls.
- **Change:** a native `bytes` type (literals in `crates/pycc_ast/src/lib.rs:188`, the
  annotation, indexing to `int`, slicing, `+`, `len`, `in`, iteration, comparison,
  `hash`), then its methods, `bytearray`, and the `encode`/`decode` bridge with CPython's
  error handlers and messages. The boundary form comes from D3. Write the card list as the
  first pull request of the series.

### E3. Decorators, `NamedTuple`, `with`, local imports (M, series)

- **Why:** *strict* causes 7, 17, 19, 24, 29.
- **Change, one pull request each:** user function decorators and `functools.wraps` (a
  decorated function is the object the decorator returns, so this needs D1);
  `contextlib.contextmanager`; class decorators (`functools.total_ordering` natively);
  `typing.NamedTuple` as a frozen native class with tuple protocol; the `with` statement
  for native classes with `__enter__`/`__exit__` and for objects; `import` inside a
  function or under `try`/`if` at module level.

### F1. `i64`-carried `int` locals (L, DESIGN FIRST)

- **Why:** *float* P1, *int* S4 and F2. An `int` local that only ever meets values fitting
  `i64` still lives as a tagged 63-bit word: prefix_sum_np spends 21-27 Ir per element
  where Rust spends 3-6, sieve's count loop 7 against 2.4, and fib's accumulator form is
  slower than its recursion.
- **Design question:** a storage class with two slots, `raw: i64` and `big`, with the
  invariant "`big == 0` means the value is `raw`", selected by a function-level analysis
  next to `int_range.rs`; which locals qualify, how exception edges, closures and
  generators are excluded (as `tagged_locals.rs` does), and how it composes with C6.
  *float* P1 has the per-operation sketch.
- **Deliverable:** a design file with cards and a prototype measurement on prefix_sum_np.

### F2. Call overhead in strict bodies (M, DESIGN FIRST)

- **Why:** *tomli* section 2 (strict kernel: `parse_key_part` 151 Ir per call against
  mypyc's 54) and *float* X1, X2: three pending-exception polls in a row, a global-init
  flag test, a retain/release pair around every call, runtime declarations with no
  attributes so list headers are reloaded.
- **Design question:** which of these go away with (a) internal functions returning
  `{value, raised}` instead of polling a global, (b) borrowed arguments for parameters a
  callee neither rebinds nor stores, (c) `nounwind` and memory attributes on the runtime
  declarations that are proved not to raise or touch compiled code's memory. Each needs
  its soundness argument and a per-program measurement (*int* G2 measured one of them as
  a regression on collections_bfs).
- **Deliverable:** a design file with cards; needed for v0.16 accept 2.
