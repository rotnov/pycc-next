# pycc-next vs rustc -O on fib / sieve / collections_bfs: root causes of the typed-code gap

Investigation only; nothing in `/home/user/pycc-next` was changed. Binary under test:
`target/release/pycc` as found. x86_64, valgrind callgrind (`Ir` = instructions executed).
All scratch files, prototypes and scripts are in `docs/design/typed-code/prototypes/rust-gap-int/`.

## 0. Headline numbers (measured)

| program | pycc Ir | Rust Ir | Ir ratio | wall here (median, pycc / Rust) |
|---|---|---|---|---|
| fib(32) | 141.47 M | 69.57 M | 2.03x | 12.2 ms / 8.8 ms |
| sieve | 594.48 M | 164.69 M | 3.61x | 56.6 ms / 26.2 ms |
| collections_bfs | 1950.36 M | 550.40 M | 3.54x | 133.9 ms / 65.8 ms |

**Startup/teardown is not a cause.** Empty program: pycc 486,651 Ir vs Rust 425,247 Ir;
1.1 ms vs 1.0 ms user time, 95 vs 78 minor page faults. That is 0.06 M Ir of difference
against gaps of 72 M / 430 M / 1400 M: under 0.1% of every gap. Cache misses are equal
on both sides for sieve (D1 misses 7.88 M vs 7.72 M) and close for bfs (5.79 M vs 4.26 M).
The whole gap is in the hot loops and in the runtime calls made from them.

How the prototypes below were measured: `PYCC_DUMP_LLVM` gives `<name>.ll.pre.ll`; I edited
that IR by script, ran `opt -passes='default<O3>'` + `llc -O3` and linked against
`target/release/libpycc_rt.a` (`mk.sh`, `run.sh`). This pipeline reproduces the real builds
within 3% (fib 137.9 M, sieve 593.7 M, bfs 1900.9 M), so **deltas below are against these
harness baselines**. Runtime prototypes are a scratch *copy* of `crates/pycc_rt` built
out of tree (`rtproto/`, diffs in `proto_rt_dict.diff`, `proto_rt_list.diff`).
"Verified" = the modified program printed the right answer and I counted its Ir.
"Prototype by assume" = I injected `llvm.assume` facts a compiler analysis would have to
establish; it measures the payoff of the fact, not the analysis. "Inference" = not measured.

Representation facts needed to read the rest: an `int` is one tagged word, odd = smallint
`2v+1` (63-bit), even non-zero aligned = heap bigint (`crates/pycc_codegen/src/int_fast.rs`
module doc). A list header is `{len, data, ...}`; `list[bool]` stores bytes.

---

## 1. collections_bfs (gap 1400 M Ir) -- mostly the runtime, and it is cheap to fix

Phase split, measured with two cut-down programs (`bfs_nocnt.*`, `bfs_cntonly.*`):
BFS loop + list fill: pycc 976.5 M vs Rust 184.2 M. Counter loop + list fill: pycc
1107.1 M vs Rust 396.4 M (Rust's `HashMap` pays SipHash: about 123 Ir per insert).

Inclusive Ir in the pycc build (3.0 M nodes, 3.0 M appends, 3.0 M counter increments):

| where | Ir | per op |
|---|---|---|
| `pycc_rt_dict_add_int` (`counts[d] += 1`) | 897.1 M (46.0%) | 299 |
| `pyfn_bfs_counts` own code | 610.5 M (31.3%) | ~150 per BFS node + count loop |
| `pycc_rt_list_append` -> `list::deque::append` | 193.5 M (9.9%) | 64.5 |
| `pycc_rt_deque_popleft` (+ `require_deque`) | 132.0 M (6.8%) | 44 |
| `pycc_rt_list_repeat` (`[-1] * n`) | 98.5 M (5.1%) | 33 per element |

### B1. `counts[d] += 1` costs 299 Ir; a smallint fast path makes it 52 -- VERIFIED, -741 M (-39%)

Evidence (callee tree of `pycc_rt_dict_add_int`, per call): `value::hash_or_raise` ->
`value::hash` -> `pycc_rt_hash_int` = 83 Ir to hash a smallint (kind dispatch, optional-kind
test, `unsigned_abs() % MODULUS`); `Table::find` not inlined = 50; `int_arith::int_add` ->
`encode_i128` = 61 Ir to add two smallints through `i128`; `rc::release_word` ->
`release_word_into` = 42 for the keep-alive `pycc_rt_dict_incref`/`decref` pair that exists
only for a `defaultdict` factory; own code 63.

Fix, `crates/pycc_rt/src/dict.rs`, `pycc_rt_dict_add_int`: before the existing body, take a
fast path when `key_kind == LIST_KIND_INT`, `key` and `n` are smallint words, and the table
is non-empty: hash inline (`v = key >> 1`; if `-(2^61-1) < v < 2^61-1` then
`hash = if v == -1 { -2 } else { v }`, which is exactly what `pycc_rt_hash_int` returns in
that range), probe with a new `#[inline(always)] Table::find_word(key, hash)` that matches
only on `hash == h && k == key` (word identity) and returns `None` on `EMPTY`; if found and
the stored value is a smallint, `entry.2.checked_add(n - 1)` (the tagged-add identity) and
store. Anything else (miss, bigint, bool-marker key, overflow) falls through to the old code
moved into `#[inline(never)] dict_add_int_slow`. Soundness: the fast path runs no user code
(so no keep-alive is needed), word-equal ints are equal, a miss by word identity only means
"take the slow path", and overflow to bigint is preserved by `checked_add`.
Measured: 1900.9 M -> 1339.9 M with the fast path alone; -> with the slow path split out
and the inlined probe, `pycc_rt_dict_add_int` is 156.0 M total (52 Ir/op) instead of 897.1 M.
Size S (one file). Risk low. Tests: a Counter/dict `+=` oracle test with keys `-1`, `-2`,
`True`/`1` mixed, `2**61-1`, `2**61`, a bigint key, a value that crosses `2**62` (must become
a bigint), a missing key on a plain `dict` (KeyError) and on a `defaultdict(int)`.
The same pattern (inline smallint hash, word probe, no `i128`) applies to
`pycc_rt_dict_get*`/`dict_set` for int keys and to `int_arith::int_add/sub/mul`
(`encode_i128` is 28 Ir on every runtime smallint add) -- inference, not measured.

### B2. `[-1] * n` retains every element: 33 Ir per element -- VERIFIED, about -85 M (-4.5%)

Evidence: `pycc_rt_list_repeat` 39.0 M own + `rc::retain_word` 45.0 M (3,000,000 calls, the
kind `match` is not inlined) + memcpy 14.5 M. Rust's fill is a 24 M memset.
Fix, `crates/pycc_rt/src/list.rs`, `pycc_rt_list_repeat`: skip the retain loop when no
source word can own a reference: rc kind `b'i'` and every *source* item is a smallint (check
the short source list, not the result); better, retain each counted source word `count`
times instead of walking the result. Sound: a smallint/bool word owns nothing.
Size S. Test: `[10**30] * 3` then drop two lists (refcount balance under the leak counters),
`[x] * 0`, `[1, 2] * n`.

### B3. deque `append`/`popleft` are 64 / 44 Ir, with non-inlined guards -- VERIFIED, about -170 M (-9%)

Evidence: `pycc_rt_list_append` 19 Ir + `deque::append` 41 Ir (maxlen tests first, then the
room test); `pycc_rt_deque_popleft` 26 + `require_deque` 18 (a separate call because it
contains a `format!`). Rust `VecDeque` push/pop are ~10 Ir inline.
Fix, `crates/pycc_rt/src/list/deque.rs`: make `require_deque` `#[inline(always)]` with the
raising part in a `#[cold] #[inline(never)]` function; give `append` a first-line fast path
`maxlen < 0 && head + len < cap` and move the rest to `#[inline(never)] append_slow`;
`#[inline(always)]` on `take_front`. Measured: `pycc_rt_list_append` 193.5 M -> 87.0 M
(29/op), `pycc_rt_deque_popleft` 132.0 M -> 69.0 M (23/op). Size S, risk low (pure
restructuring). Test: existing deque tests plus `maxlen=0`, `maxlen=k` rollover, popleft on
empty.

**B1+B2+B3 together, verified: 1900.9 M -> 920.0 M Ir (-52%), wall 134 ms -> 81 ms
(Rust 66 ms).** No compiler change, no semantic change.

### B4. Index normalisation on every `dist[x]`: see G1 -- VERIFIED, -51 M on top of B1-B3 (869.0 M, wall 72 ms)

### B5. Tag tests, overflow checks, bigint-release checks on `n`, `a`, `b`, `u` -- prototype by assume

Evidence: the BFS loop body is ~150 instructions per node; `objdump` shows for each of
`(2*u) % n` and `(u+1) % n`: operand tag test, `2*u` overflow test, floor-mod sign fix-up
(`xor/sar/and/test/cmove/add`, 7 Ir), result re-tag; before each store into `u`/`a`/`b` a
6-instruction "is the old value a heap bigint" test (`test $3; sete; test; setne; test; je`);
for each `dist[x]` a second tag test of the index.
Measured on the BFS-only program (base 924.0 M, with G1 879.0 M): facts "n, a, b are
smallints in range" -> 801.0 M (-78 M); adding the same for `u` -> 736.5 M (-65 M more).
How to get the facts soundly: `n` via G3 (smallint parameter clone). `a`, `b` then follow
from one new rule in `crates/pycc_codegen/src/int_range.rs`, `expr_range`: `x % k` where
only `k` has a range `[lo, hi]` (any sign) lies in `[min(lo + 1, 0), max(hi - 1, 0)]`
(Python's `%` takes the divisor's sign; `k == 0` raises before a value exists) -- today the
rule requires `k.lo > 0`. `u` comes out of a `deque[int]`, whose elements may be bigints:
proving otherwise needs per-container element facts (size L); I would not do it now.
Size M (depends on G3). Risk: an unsound range is a silent wrong answer, so the rule needs
a property test against CPython for all sign combinations.

### B6. Calls for `append`/`popleft` instead of inline code -- inference, about -100 M
After B3 they still cost 29 + 23 Ir per node plus an `exc_pending` load/test after
`popleft`. Emitting the fast path inline (`crates/pycc_codegen/src/list.rs`, where
`pycc_rt_list_append` and `pycc_rt_deque_popleft` are called: `if head + len < cap { data[len]
= w; len += 1 } else call`) would bring them near Rust's ~10 Ir. It needs `head`/`cap`/
`maxlen`/`flavor` offsets exposed as a layout contract. Size M.

### What is inherent in bfs
`list[int]` elements may be bigints, so each `dist[x] < 0` keeps a tag test (2 Ir),
`dist[u] + 1` keeps a tag test and a `jo`, and a store into `dist` must test whether the
overwritten word was a heap bigint (6 Ir). About 13 Ir per discovered node, ~40 M Ir (2%
of today's total; inference from instruction counts). Expected end state after B1-B6:
roughly 650-700 M Ir vs Rust 550 M (1.2-1.3x), with pycc *ahead* of Rust on the Counter
phase (52 Ir vs ~123 Ir per increment).

---

## 2. sieve (gap 430 M Ir) -- loop-carried tagged ints

`pyfn_count_primes` is 584.1 M of 594.5 M. Inner loop `while j <= limit: is_prime[j] =
False; j += i` runs 21.74 M times at **23 Ir per iteration; Rust: 6** (`cmp; jae; movb; add;
cmp; jbe` -- Rust keeps its bounds check too). Annotated pycc loop (`sieve_py`, 0x1bcc0):

```
mov  %rbp,%r12
test %r12d,%ebx ; je        tag test of j and limit           2
cmp  %rsi,%r12 ; jg         j <= limit                        2  (needed)
test $1,%r12b  ; jne        tag test of j again, for the index 2
mov ; sar $1                untag                              2
mov (%r14),%rdx             reload len                         1
mov ; sar $63 ; and ; add   negative-index normalisation       4
cmp ; jae                   bounds check                       2  (needed)
mov 8(%r14),%rax            reload data pointer                1
movb $0,(%rax,%rcx)         the store                          1  (needed)
test %r12d,%r15d ; je       tag test of j and i                2
mov ; add ; jno             j += i with overflow test          3
```
The count loop `for flag in is_prime: if flag: count += 1` is 7 Ir per element (10 M
elements) against Rust's 2.4 (unrolled by 8).

### S1. Generalise the smallint loop version to non-literal steps and to counted `while` loops (G4) -- prototype by assume: 593.7 M -> 257.5 M (wall 56.6 -> 41 ms)

Why LLVM cannot do it: every arithmetic slow path (`pycc_rt_int_add`, bigint release) joins
back into the loop, so after the first iteration `j` is "small or bigint" again.
`crates/pycc_codegen/src/for_range_fast.rs` already solves exactly this for
`for v in range(a, b, k)` by testing the bounds once and counting with a raw `i64`
(measured: a literal-step loop storing into the same list is 8 Ir/iteration,
`sieve_lit.py`), but `versionable_step` accepts only `MirExpr::IntLiteral` steps.
Two consequences, both measured:
- the benchmark's `while` loop takes the generic path (23 Ir/iteration);
- the *idiomatic* form `for j in range(i * i, limit + 1, i)` is twice as slow as the
  `while` form: **1224.2 M Ir, 52 Ir per iteration** (`sieve_range.py`) -- the generic
  `ForRange` with a runtime step re-tests step sign, tags and bigint ownership every time.

Fix part 1 (S-M), `for_range_fast.rs` + caller `stmt/range_loop.rs:301`
(`emit_for_range_stmt`): let `versionable_step` return `Literal(k)` or `Dynamic`. For
`Dynamic`, extend the run-time guard (`bounds_are_small`) with: step word is a smallint,
`1 <= step_raw <= MAX_STEP` (negative or zero dynamic steps keep the generic loop, which
also raises `ValueError` for 0). Then `i + step_raw` cannot overflow for the same reason as
today (`|i| < 2^62`, `step <= 2^40`), `predicate` is `SLT`, and `emit` takes the step as an
`IntValue`. Everything else in `emit` is unchanged.

Fix part 2 (M), `stmt/range_loop.rs`, `emit_while_stmt`: recognise the counted `while`:
`MirStmt::While { test: v <op> bound, body }` with `op` in `<`, `<=` where
(a) `v` is an `int` function local in an `alloca`, not borrowed (same test as
`for_range_fast::hoist_release`), (b) the last top-level statement of `body` is
`v = v + step`, and that is the only binding of `v` in `body` (`collect_stmt_bindings`),
(c) `bound` and `step` are an `IntLiteral` or an `int` function local (alloca) that `body`
does not bind, (d) `body` has no `continue` for this loop, passes `for_range_fast::is_flat`,
and the loop has no pending `else` flag. Guard, tested once before the loop: `v`, `bound`,
`step` are smallints, `step_raw >= 1`, and `bound_raw + step_raw <= 2^62 - 1`. Under the
guard every value `v` takes is `<= bound + step`, hence a smallint, so the loop can keep `v`
as a raw `i64` phi, hand the body `(i << 1) | 1` exactly as `for_range_fast::emit` does, and
on normal exit store the tagged final value (the first value that failed the test -- a
`while` leaves it in `v`, unlike `range`); `break` leaves the current value, already stored.
Guard false -> the existing generic loop, so bigints, `v` unbound, and all exceptions behave
as today. The symmetric `>`/`>=` with `v = v - step` can follow.
In sieve, `limit` is a parameter, `i` a local, `j` the variable: all conditions hold.

Payoff: with facts equivalent to what the guard establishes the inner loop is 8 Ir
(`mov; shr; cmp; jae; movb; add; cmp; jbe`) and the program 257.5 M Ir (289.3 M without S3).
Caveat: my prototype also assumed `j >= 0`; the guard does not give that, so the 4-Ir
index normalisation stays unless G1 is done too (then 8-9 Ir). Risk: medium -- the body is
emitted twice (the existing restrictions of `for_range_fast` apply), and the final-value
store is new. Tests (oracle, native and `--ext`): final value of `v` after the loop for
`<`/`<=`, `break`, zero iterations, `v` used after the loop, `bound` or `step` equal to
`2**62 - 1`, a bigint `bound`, a negative `step` (infinite loop in Python: test with a
`break`), `step` rebound inside the body (must not be versioned), nested loops.

### S2. `resolve_index` normalises before testing (G1) -- VERIFIED: 593.7 M -> 506.7 M (-14.7%) alone
See G1. Overlaps S1: once the loop is versioned only the sign question remains.

### S3. Slow-path calls block hoisting of `len`/`data` loads -- VERIFIED: -32 M alone (562.0 M)
See G2; weak and program-dependent.

### S4. Count loop, 7 vs 2.4 Ir per element (46 M, 8% of today) -- not solved
`count += 1` is a tagged add with a `jo` and a slow-path join, so the loop is neither
unrolled nor turned into `count += flag`. With `count` assumed in range LLVM still emits
`add; cmpb; cmove` (7 Ir; "cost-model: not beneficial"); a `!range [0,2)` on the bool load
did not help either. Reaching Rust here needs an untagged `i64` counter (a raw
representation for range-proven locals), which is a larger design step. Inference: L.

### What is inherent in sieve
Nothing semantic: Rust keeps the bounds check as well. Expected after S1+G1: ~250-290 M
Ir vs 165 M (1.5-1.75x); the rest is S4 and the tagged induction word kept alive.

---

## 3. fib (gap 72 M Ir) -- the wall-time gap is the missing accumulator loop, not the tag tests

Per call: pycc 20.0 Ir, Rust 9.8 Ir. Rust executes **3,524,561 calls, half of pycc's
7,049,155**: LLVM's tail-recursion elimination turns `fib(n-1) + fib(n-2)` into
`acc += fib(n-1); n -= 2; loop` because the add is a plain wrapping `add`. pycc's add is
`(a & b & 1) ? a + (b-1) with jo : pycc_rt_int_add`, followed by a parameter release test,
so the pass does not apply.

pycc non-leaf path (26 instructions; leaf 13): `push x3; mov; test $1,bl; je` (param tag);
`cmp; jl`; `lea; call; mov; lea; call; mov`; `and; test $1; je` (result tags); `lea; add; jo`;
`test $3,bl; je` (is the parameter a heap bigint to release); `pop x3; ret`.

Reference point, measured: the Rust twin with the overflow *kept*
(`a.checked_add(b)`, `fib_chk.rs`) is 109.7 M Ir and loses the accumulator loop too.
Wall at fib(38) on this machine (median of 9): pycc 184-193 ms, checked Rust 165-169 ms,
Rust 117-124 ms. So about three quarters of the wall gap is the accumulator loop.

### F1. Smallint parameter clone (G3) -- VERIFIED: 137.9 M -> 99.2 M Ir (-28%), but NO wall change here
Prototype (`fib.f1.ll`): `pyfn_fib` becomes a wrapper `if n & 1 { pyfn_fib_small(n) } else
{ pyfn_fib_generic(n) }`; the clone knows its parameter is a smallint, so the entry tag
test and the epilogue release test disappear and LLVM shrink-wraps the leaf path to 4
instructions. Ir is then *below* checked Rust. Wall at fib(38): 180-186 ms vs 184-193 ms,
inside the noise: this code is bound by call/return and the stack round trip, not by
instruction count. So F1 is not a fib fix; it is the prerequisite for B5 and helps S1.

### F2. Accumulator loop under exact-int semantics -- inference, size L, do last
The transformation is *valid* for Python `int`: exact addition is associative and
commutative, the call order is preserved, and `docs/DEVIATIONS.md` already states that
compiled code recurses on the native stack (no `RecursionError` emulation). It must stay
restricted to `int` `+`/`*` (not `float`, not `str`). But doing it at MIR level only pays
if the resulting loop is clean: the hand-written loop form (`fib_acc.py`) compiled by
today's pycc is **247.2 M Ir and 231-236 ms -- slower than the recursion**, because `acc`
and `n` become loop-carried tagged locals (6 pushes, bigint-release test of the old `acc`,
`exc_pending` test after the call, tag tests). It needs loop-carried ints solved first.

### What is inherent in fib
The overflow test on the result (1 `jo`) and, as long as results are tagged words, the
result tag test (3 Ir). Until F2 a ~1.35-1.5x wall gap to wrapping Rust remains; against
Rust with the same overflow semantics pycc is at 1.1x today.

---

## 4. Cross-program compiler fixes referenced above

**G1. Test the index unsigned first** -- `crates/pycc_codegen/src/list.rs`, `resolve_index`
(same pattern in `tuple_index.rs`). Today: `position = index < 0 ? index + len : index;
position <u len`. Emit instead: `if index <u len -> ok(position = index)`, else a cold block
`from_end = index + len; if from_end <u len -> ok(position = from_end) else IndexError`.
Identical results for every `index` (`index <u len` means `0 <= index < len`; `len < 2^63`
so `index + len` cannot wrap for a negative index and fails the test for `index >= len`).
VERIFIED: sieve -87 M (-14.7%), bfs -51 M after B1-B3. **Measured regression to watch:**
in a loop already versioned by `for_range_fast`, where LLVM had proved the index
non-negative, it cost +1 Ir/iteration (`sieve_lit.py`: 170.4 M -> 190.4 M, an extra `mov`
from the new phi). So gate it: when `rt.int_ranges` proves `index >= 0` emit only the
unsigned test (no select, no phi); otherwise the two-block form; and check both `sieve.py`
and a literal-step `for` loop before merging. Size S.

**G2. Memory attributes on non-raising int helpers** -- `crates/pycc_codegen/src/rt_fns/
declare.rs`: `pycc_rt_int_add/sub/mul/cmp`, `pycc_rt_bigint_retain/release` declared
`memory(inaccessiblemem: readwrite) nounwind willreturn` so a slow-path call no longer
forces a reload of `len`/`data`. Sound only for helpers that neither raise (they must not
write `pycc_rt_exc_pending`, which compiled code reads) nor touch memory compiled code
loads directly; the six named ones do not set an exception in the sources I read
(`int_arith.rs`), but each must be re-checked, and `pycc_rt_int_untag_checked`,
`floordiv`, `floormod`, `pow`, shifts raise and must NOT get it. VERIFIED mixed: sieve
-32 M, bfs BFS-phase **+7.5 M**. Low priority; do only with a per-program measurement.

**G3. Smallint parameter clone** -- `crates/pycc_codegen/src/compile/declare_functions.rs`
(`declare_user_functions`) and `compile/bodies.rs` (`emit_function_bodies`, where
`int_range::int_ranges` is called). For a function with `int` parameters, emit the body
twice: `pyfn_f$small` (internal linkage) in which each `int` parameter that the body never
rebinds is a range source `[-2^62, 2^62 - 1]` in `IntRanges::locals` (so its tag tests and
its `emit_param_release` in `bigint_rc.rs` are skipped), and the generic body; `pyfn_f`
becomes `if all int params odd -> tail call small else tail call generic` (mark it
`alwaysinline` so call sites with provably small arguments reach the clone directly).
Sound because the clone is entered only when the guard holds and the parameters are not
rebound. Cost: code size x2 for such functions -- restrict to functions that are
self-recursive or contain a loop, and measure `.text` (bench skill, step 7). Size M.
VERIFIED on fib as a hand-made IR prototype (-28% Ir).

**G4. Counted-loop smallint versioning** -- section S1.

## 5. Recommended order

1. B1, B2, B3 (runtime only, three S changes): bfs 3.5x -> 1.67x by Ir, wall 134 -> 81 ms.
2. G1 (S): sieve -15%, bfs -5%; mind the gated form.
3. G4 part 1 then part 2 (S-M, M): sieve to ~1.6x; also fixes the 2x penalty of
   `range(a, b, step)` with a runtime step.
4. G3 (M), then B5's `%` range rule (S once G3 exists).
5. B6 (M). 6. F2 / S4 (L) only after loop-carried ints are clean. G2 optional.

## 6. Not verified / limits
- Everything was measured on x86_64 only; wall times are from a shared machine (medians of
  9-21 fresh processes) and are indicative. fib wall numbers use fib(38).
- B5, S1 payoffs come from injected `llvm.assume` facts, not from an implemented analysis;
  S1's 257.5 M additionally assumed a non-negative start.
- B6, F2, S4 and the "expected end state" figures are estimates.
- The runtime prototypes were only run on this benchmark; the repository's test suite was
  not run against them (no build in the shared tree).

## 7. Files (all under docs/design/typed-code/prototypes/rust-gap-int/)
`mk.sh`, `run.sh` (IR -> binary -> Ir), `annot.py` (per-instruction Ir on `objdump`),
`e3.py` (G1 rewrite), `e4.py` (assume injection), `proto_rt_dict.diff`,
`proto_rt_list.diff` (runtime prototypes B1-B3), `fib.f1.ll` (G3 prototype),
`sieve_range.py`, `sieve_lit.py`, `fib_acc.py`, `fib_chk.rs`, `bfs_nocnt.*`,
`bfs_cntonly.*`, callgrind outputs `cg.*`.
