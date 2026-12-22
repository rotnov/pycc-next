# Gap to Rust on typed code: root causes per benchmark (x86_64, callgrind)

Tree: `/home/user/pycc-next` at `7714b9bb` (branch `docs/v0.14-typed-code`), existing `target/release/pycc`,
rustc 1.97.1 `-O`, LLVM 22, valgrind 3.22. Nothing in the repo was changed. All scratch files, IR dumps,
prototypes and scripts are in `docs/design/typed-code/prototypes/rust-gap-float/`.

Legend: **[M]** = measured here (callgrind Ir, or interleaved wall time, min of 15-21 runs);
**[P]** = measured on a prototype made by editing pycc's dumped LLVM IR and relinking against the
unchanged `libpycc_rt` (not a compiler change; proves the effect, not the implementation);
**[I]** = inference from reading IR/asm, not measured.

## 0. Summary

| program | pycc Ir | Rust Ir | Ir ratio | wall (min) pycc / Rust | dominant cause | after the top fix [P] |
|---|---|---|---|---|---|---|
| empty program | 0.49M | 0.43M | - | 1.6 / 1.3 ms | - | - |
| nbody | 644.4M | 295.4M | 2.18x | 56.6 / 24.0 ms | `d2 ** 0.5`: bit-exact-with-glibc-`pow` proof + 12% `pow` fallbacks | 440.5M, 28.0 ms |
| spectral_norm | 245.0M | 106.4M | 2.30x | 13.7 / 9.1 ms | int tree retagged then untagged before `int -> float` | 155.4M, 9.9 ms |
| mandelbrot | 335.2M | 220.7M | 1.52x | 33.6 / 33.3 ms | none that costs time (parity confirmed) | - |
| stencil2d (kernel `relax`) | 165.9M | 46.5M | 3.57x | 7.44 / 2.49 ms kernel | byte-stride GEP defeats LLVM's vectorizer | 47.2M, 2.45 ms |
| prefix_sum_np (kernel) | 480.3M | ~83M | 5.8x | 29.1 / 13.9 ms kernel | tagged-int `acc` / `best` in the loop | not prototyped |

Startup/teardown is negligible everywhere: 0.49M Ir (pycc) vs 0.43M (Rust), i.e. <0.2% of any program; the
~0.3 ms process-start difference only shows in spectral_norm's 9-13 ms total.

Recommended order (value per effort): **ST1** (S, stencil to parity) -> **S1** (S, spectral to ~1.08x) ->
**N1** (S-M, nbody to ~1.15x, needs a one-line benchmark source change or a policy decision) -> **P1** (L, prefix_sum).
Everything else is small (<= 5% Ir each, no measurable wall time).

How the prototypes were built (reusable): `irbuild.sh <in.ll> <out> [pre]` (opt `default<O3>` + llc + the same
`cc main.o -L target/release -lpycc_rt -lm` link pycc runs), `ndlink.sh` (same for the embedded numpy executables,
with the link inputs captured by a fake `cc` in `fakebin/`), `perinstr.py <callgrind.out> <exe> <fn>`
(per-instruction Ir joined with objdump), `tm.py` (interleaved wall timing).
Note: `opt`/`llc` on a `PYCC_DUMP_LLVM` `.pre.ll` need `-mtriple=x86_64-unknown-linux-gnu` (the dump has no
triple; without it the SLP/loop vectorizers silently do nothing).

---

## 1. nbody  (pycc 644.4M Ir vs Rust 295.4M; 56.6 ms vs 24.0 ms)

[M] Per function: `pyfn_advance` 564.6M, libm `__ieee754_pow_fma` 61.1M, `pow` wrapper 13.3M. Rust: `main` 295.0M.
Per body pair (5.0M pairs): pycc 87 Ir inline + 2.8 (slow-path spills) + 14.9 (`pow`) = ~105; Rust 44.

### N1. `d2 ** 0.5` is not `sqrt`: 61% of the Ir gap, ~88% of the wall gap  **[M]/[P]**

Evidence. The inner loop contains, after the `d2` computation (file `adv.pycc.cost`):

```
movq %xmm2,%rax; lea; shr $0x35; cmp $0x3fe; ja slow      ; base positive normal?
sqrtsd %xmm2,%xmm0
movq; mov; and; lea; inc; mov; shr; shr; and; sub; add; shl; imul $0xe1; imul; shr; mov; sub; add; add; cmp; ja slow   ; 20 integer ops: residual proof
...
slow (604,994 of 5,000,000 iterations = 12.1%): spill 6 values, call pow@plt, reload 9 values
```

Source: `crates/pycc_codegen/src/float_fast.rs`, `emit_pow` -> `emit_pow_half` (`SQRT_PROOF_NUMERATOR`). It is
deliberate: glibc's `pow(x, 0.5)` differs from `sqrt(x)` in the last bit for ~1 input in 1000, CPython prints
`pow`'s, so `sqrt` is used only when an exact integer residual proves `pow` must return the same double
(|error| < 0.44 ULP), else libm `pow`. Cost: 25 Ir of proof on every iteration, plus a 12% poorly predictable
branch to a ~146 Ir fallback.

[P] Forcing the proof branch to "proven" (pure `sqrtsd`, file `nb_e1.ll`): 629.4M -> **440.5M Ir**, wall
**55.1 -> 28.0 ms** (Rust 24.0). The program's printed output is unchanged, but that is luck of this input, not a
guarantee.

This part of the gap is **inherent to Python semantics as pycc defines them** (bit-identical to CPython on glibc):
~203M Ir / ~27 ms. The Rust twin calls `d2.sqrt()`; a Rust twin that really computes `powf(0.5)` costs 1011M Ir [M]
(`nbody_powf.rs`), i.e. pycc already beats the like-for-like Rust.

The like-for-like Python is `math.sqrt(d2)`, and that is where the real compiler defect is:

[M] `math.sqrt(d2)` (`nbody_sqrt.py`) compiles to an out-of-line call `pycc_rt_math_sqrt` (22 Ir per call,
110M total) + a `pycc_rt_exc_pending` load/test after it, and because the function now contains a runtime call,
`borrowed_locals` gives up and `c = bodies[j]` gets `incq 0x20(%r12)` / `decq 0x20(%r15)` per iteration and the
loop spills dx/dy/dz to the stack: 677.5M Ir total (worse than `** 0.5` in Ir, though 43.6 ms wall).
[P] Replacing the call by `x < 0 ? runtime : llvm.sqrt` in that IR (`nb_sq_inl.ll`): 505.5M Ir, 29.7 ms; the
remaining 65M over `nb_e1` is exactly the refcount traffic that step 3 below removes.

Fix (S-M, three small edits):
1. `crates/pycc_codegen/src/float_fast.rs`: add `emit_math_sqrt(x)`: `fcmp olt x, 0.0` -> cold block calling
   `rt` `pycc_rt_math_sqrt(x)` (raises CPython 3.15's `ValueError: expected a nonnegative input, got ...`) followed
   by `crate::exception::jump_to_exception_target` (the cold call always raises for x < 0, so it never rejoins,
   same shape as `pow_half_raise`); otherwise `rt.sqrt_f64` (`llvm.sqrt.f64`, already declared in
   `rt_fns/declare.rs`). Sound because for every non-negative, NaN, +inf or -0.0 argument CPython's `math.sqrt`
   returns exactly libm `sqrt` (correctly rounded = `sqrtsd`) and raises nothing (`pycc_rt::math_float::checked`:
   NaN in -> NaN out is not an error; -0.0 -> -0.0; `olt` is false for NaN and -0.0).
   `math.fabs` (`llvm.fabs`) and `math.copysign` (`llvm.copysign`) can be done the same way with no guard at all.
2. `crates/pycc_codegen/src/rt_call.rs::emit_rt_call`: dispatch `call.sig.symbol == "pycc_rt_math_sqrt"` (and
   fabs/copysign) to it before the generic path, next to the `REGION_INTACT_SYMBOL`/`extend_scratch` intercepts;
   `crates/pycc_codegen/src/exception.rs::expression_can_set_exception`: return `false` for those symbols (the
   cold path guards itself), which removes the `exc_pending` load after the call.
3. `crates/pycc_codegen/src/borrowed_locals.rs` (the allowlist walk, `stmt_is_admitted`/its expression twin): admit
   `MirExpr::RtCall` whose symbol is one of `pycc_hir::builtins::math::float_math`'s symbols and whose arguments are
   all `float`/`int`/`bool`: these runtime functions take and return `f64`, run no Python code and touch no
   container, so they cannot remove a list element. (Do not admit the `math.log*` int variants taking a bigint
   word without checking they only read it.)
4. Then change `bench/py/nbody.py` to `import math` / `math.sqrt(d2)` (both in `advance` and `energy`) so both twins
   compute the same thing, or keep `** 0.5` and state in the benchmark notes that the row measures `pow` semantics.
   Alternative policy (not recommended without an owner-level decision): document in `docs/DEVIATIONS.md` that
   `x ** 0.5` returns the correctly rounded `sqrt` and delete `emit_pow_half`'s proof; that silently changes
   last-bit results vs CPython for ~0.1% of inputs.

Estimated result: nbody ~425M Ir (2.18x -> ~1.45x Ir), wall ~1.15x Rust [P for the 440M/28.0 ms figure; the last
15M assumes the 5-instruction positive-normal range test becomes one `ucomisd`+`jb`].
Risk: low. Tests: oracle test (`oracle-test` skill) with `math.sqrt` of 0.0, -0.0, 4.0, 1e-320, inf, nan, -1.0
(ValueError text), -inf, an `int` argument, a bigint argument > 1e308 (OverflowError from the int->float
conversion); a codegen test asserting no `pycc_rt_math_sqrt` call and no `incq` on the hot path of the nbody loop
(`objdump` grep, as `bench` skill item 6 suggests); `bench/package_check.py --instructions` unaffected.

### N2. Remaining per-pair overhead after N1 (66 Ir vs Rust 44), in order

| cause | Ir/pair | total | where | status |
|---|---|---|---|---|
| no SLP vectorization: Rust uses `movupd/subpd/mulpd` on (x,y) and (vx,vy); pycc is all scalar because slots are 16 bytes apart (`word`, `assigned` flag interleaved), so x and y are not adjacent | ~3-9 | 15M [P] | `pycc_rt/src/instance.rs` (`InstanceSlot`, `INSTANCE_SLOT_SIZE = 16`), mirrored in `pycc_codegen/src/attr_slot.rs` (`SLOT_SIZE`, `slot_field_ptr`) | [P] packing the words contiguously (flags after them) makes SLP fire (66 packed-double instructions instead of 19) but saves only 15M Ir (2.4%) and **0 ms**. Size L (ABI of every instance, `--ext` shim, rc release walk). **Do not do it for speed.** |
| `c = bodies[j]`: bounds check (`cmp; jae`) + reload of the list data pointer + element pointer load | 4 | 20M | `pycc_codegen/src/list.rs` / `container_access.rs` | bounds check is **inherent** (IndexError; `n = len(bodies)` could be stale in principle) = 2 Ir. The data-pointer reload (1 Ir) is hoistable: see X2 below. |
| `ZeroDivisionError` test on `dt / (d2*sqrt)` (`ucomisd; jne; [jp]`) | 3 | 15M | `float_fast.rs::emit_div` | **inherent** |
| positive-normal range test before sqrt (5) vs needed `ucomisd; jb` (2) | 3 | 15M | goes away with N1 | - |
| tagged shadow of `j` kept alive for the epilogue (`add $2,%r12`) | 1 | 5M | `for_range_fast.rs` | [I] minor |
| `b.x/b.y/b.z/b.m` reloaded each pair (Rust hoists them because `i != j`) | 0-4 | <=20M | LLVM LICM cannot hoist a load past the in-loop bounds-check exit without `dereferenceable` | [I] see X2. Note `b.vx` reload/store per pair is **inherent** and Rust does it too (b and c may alias in Python; in Rust they are slots of one slice). |

Other loops [M]: outer `for _ in range(steps)` runs the generic tagged-int loop, ~45 Ir per step = 22.5M (3.5%):
`for_range_fast.rs` only emits the raw-`i64` version for bodies with at most one level of nested loops, and this
body has two. Position update loop: 16 Ir/body vs Rust ~11 (no SLP) = 13M. Neither is worth a dedicated change;
lifting the nesting limit of `for_range_fast` (emit the smallint version of the outermost loop only, generic inner
emission unchanged) is S-M and removes the 22.5M.

---

## 2. spectral_norm  (pycc 245.0M vs Rust 106.4M; 13.7 ms vs 9.1 ms)

[M] `pyfn_mul_av` 122.0M + `pyfn_mul_atv` 121.9M (6.4M inner iterations, 38 Ir each); Rust 16.5 Ir each
(unrolled x2). `a(i, j)` is already inlined (`leaf_inline.rs`, `alwaysinline`), no call remains.

Per-iteration breakdown of the 38 Ir (file `cgi.sn.pycc` via `perinstr.py`):
int expression `(i+j)*(i+j+1)//2 + i + 1`: 17 (Rust 4); `cvtsi2sd` 2; zero-division test 2; `divsd` 2;
`exc_pending` test after the inlined call 2; `v[j]` bounds check + data reload 3; `mulsd/addsd` 2; loop control
incl. tagged shadow of `j` 5; alignment nops 3.

### S1. The int tree is tagged, joined with the bigint path, tag-tested and untagged just to be converted to float  **[P], the whole wall gap**

Evidence (optimized IR, `mulav.ll`, block `small_range_body541`):

```
%ov13 = smul.with.overflow(%ov, %ov_value10)            ; the only real overflow
%int_tree_shr = ashr %ov_value14, 1 ; + i + 1
%ov26 = sadd.with.overflow(%ov_value23, %ov_value23)    ; retag: 2x, 63-bit check
%int_tree_ov = or i1 %ov_flag15, %ov_flag28 ; %int_tree_tag = or %ov_value27, 1
br %int_tree_ov -> slow / int_tree_join
int_tree_join: %int_tree = phi [tagged, fast], [slow results...]
  %tag_bit = and %int_tree, 1 ; br -> itof_slow / itof_fast
itof_fast: %x = ashr %int_tree, 1 ; sitofp
```

asm: `imul` twice (once for the value, once only to recompute the flag because two flags are OR-ed), `sar`, `add`,
`add %rdi,%rdi; seto`, `jo`, `test %al,%al; jne`, `or $1`, `test $1; je`, `sar $1`, `cvtsi2sd`.

Source: `crates/pycc_codegen/src/int_tree.rs::emit` always returns an encoded word (`with_overflow(sadd, raw, raw)`
+ `or 1`, then a phi with `slow`); `crates/pycc_codegen/src/expr/arith_expr.rs` (the `Ty::Float` arm, around the
`float_fast::operand(context, builder, rt, l)` calls) emits the int operand first and converts the word with
`int_fast::emit_int_to_float_guarded` (`itof_fast`/`itof_slow`).

Fix (S, one new function + one call site):
- `int_tree.rs`: add `pub(crate) fn emit_float(...) -> FloatValue` sharing `emit`'s leaf reads and `fast`/`slow`:
  fast block: `raw = fast(...)`; branch on the accumulated `overflow` flag only (no retag); `sitofp raw` -> join.
  slow block: `slow(...)` word -> `int_fast::emit_int_to_float_guarded(word)` (which releases nothing; release the
  owned slow word after converting, as `arith_expr` does today via `release_scalar_if_temporary`) -> join; phi of
  two `f64`.
- `arith_expr.rs`, `Ty::Float` arm (and the comparison path `emit_int_float_compare` if wanted): when an operand
  expression (after peeling `MirExpr::IntBoundary`) satisfies `int_tree::applies`, call `int_tree::emit_float`
  instead of `emit_expr` + `float_fast::operand`. Take care that the operand is not also emitted by the generic
  path (the current code emits `l`/`r` before the `match ty`).
- Soundness: on the fast path `raw` is the exact mathematical value (no `i64` overflow occurred), and `sitofp` of an
  `i64` is correctly rounded (round-half-even), which is what CPython's `float(int)` does for |v| < 2^63; no
  `OverflowError` is possible below 2^63. Values in [2^62, 2^63) currently detour through a bigint and
  `pycc_rt_int_to_float`, which returns the same double, so skipping the 63-bit retag changes no result. Any `i64`
  overflow still takes the unchanged per-operator slow path.

[P] (`sn_e1.pre.ll`: exactly this rewrite inside `pyfn_a`, then `default<O3>`): inner loop 38 -> 24 Ir
(`lea; lea; imul; jo; sar; add; cvtsi2sd; ...`), total **219.4M -> 155.4M Ir** (the 219.4M baseline is the same IR
rebuilt with my `llc`; the shipped binary is 245.0M because of 3 nops per iteration), wall **13.7 -> 9.9 ms**
(Rust 9.1 ms, of which ~0.3 ms is the process-start difference). The loop is bound by the divider, so the
remaining 24-vs-16 Ir does not show in time.
Risk: low. Tests: oracle test printing `1.0 / (expr)` and `expr * 0.5` for leaves around 2^31, 2^61, 2^62, 2^63
and bigints (all three paths: fast, 62-63-bit, overflow), negative leaves with `//` and `%` nodes; codegen test
that `pyfn_mul_av`'s inner loop has one `imul` and no `seto`.

### S2. Remaining 24 vs 16 Ir (no wall-time effect expected) **[I]**

| cause | Ir/iter | total | fix |
|---|---|---|---|
| `cmpb $0,(pycc_rt_exc_pending); jne` after the inlined `a(i,j)` | 2 | 12.8M | X1 below |
| `v[j]`: `cmp (%r14),%r12; jae; mov 8(%r14),%rax` (length and data pointer reloaded every iteration) | 3 | 19.2M | bounds check itself (2) is **inherent**: `n` is a parameter unrelated to `len(v)`; reloads: X2 |
| `ZeroDivisionError` test on `1.0 / float(int)` | 2 | 12.8M | **inherent** without proving `i, j >= 0` across the inlined call |
| `jo` after `imul` | 1 | 6.4M | **inherent** (bigint promotion) |
| tagged shadow of `j` (`lea 1(%rbp)`, `add $2,%rbp`) | 2 | 12.8M | minor; `for_range_fast.rs` could materialize the tagged word only at loop exit |
| no unrolling | 1 | 6.4M | follows from the in-loop exits |

Rust pays 6 Ir for `usize -> f64` that pycc does not, which is why S1 alone lands near parity.

---

## 3. mandelbrot: parity confirmed

[M] 335.2M vs 220.7M Ir (24 vs 16 Ir per inner iteration) but **33.6 ms vs 33.3 ms** wall (min of 15, interleaved):
the loop is bound by the `mulsd/addsd` dependency chain, the FP instructions are identical in both
(`perinstr.py cgi.mb.*`). The 8 extra Ir are the tagged counter `n` of the `while n < max_iter` loop:
`test %ebp,%ebx; je` (both smallints?), `cmp; jge`, `test $1,%bpl; je`, `mov`, `add $2`, `jno` vs Rust's
`inc; cmp; jne`. Of these only the `jno` (1 Ir) is inherent. `int_range.rs` cannot bound `n` because the bound
`max_iter` is a parameter; a fix would be loop versioning on "`max_iter` is a smallint" for `while` counters,
analogous to `for_range_fast.rs` (M). No time to gain here; skip.

---

## 4. stencil2d  (kernel `pyfn_relax` 165.9M vs Rust `relax` 46.5M; kernel 7.44 ms vs 2.49 ms)

[M] 7.06M elements: pycc 23.5 Ir/element scalar; Rust 6.6 Ir/element (2-wide SSE2, `movupd/addpd/mulpd`).
The pycc loop: 3 bounds checks (6 Ir), 4 scalar loads/adds + mul + store (6), 6 strided pointer bumps (6), loop
control and tagged shadow (5).

### ST1. Element addresses are `i8` GEPs scaled by a run-time *byte* stride, so LLVM versions the loop on "stride == 1" (never true)  **[P], whole gap**

Evidence (`relax.ll`, block `vector.scevcheck` in front of the hot loop):

```
%ident.check     = icmp ne i64 %nd_cache_stride145.11.peel, 1
%ident.check6322 = icmp ne i64 %nd_cache_stride1.21.peel, 1
... br i1 %127, label %nd_bounds_ok2396.preheader6674 (scalar), label %vector.memcheck
```

LLVM's loop vectorizer *did* build a vector body (it copes with the three bounds-check exits by bounding the trip
count with `umin` of the dims), but it speculates that each symbolic stride equals 1. The stride is in bytes (8 for
float64), so the check always fails and the scalar loop always runs.

Source: `crates/pycc_codegen/src/ndarray/index.rs::element_address`:
`scaled = position * stride_bytes; offset += scaled; gep i8, data, offset`.

Fix (S-M):
- In `element_address`, for a dtype whose item size is a power of two (all the supported numeric dtypes), compute the
  last axis as an *element* index: `stride_elems = stride >> log2(itemsize)`, `row = gep i8, data, <offset of the
  leading axes>`, `elem = gep <elem type>, row, position * stride_elems`. LLVM then speculates
  `stride_elems == 1`, which is true for every C-contiguous array.
- Soundness: a numpy stride is not guaranteed to be a multiple of the item size (a field view of a packed
  structured array, `np.ndarray(..., strides=...)`, `as_strided`). So `stride_elems` may only be used when
  `stride % itemsize == 0`. Do the check where the header snapshot is taken, not per access: in
  `crates/pycc_codegen/src/ndarray/mod.rs` (`NdCache`, `write_cache`/`refresh_if_stale`, the `strides` slots) store
  the stride in elements plus one `i1` "exact" slot per array; `element_address` branches on that loop-invariant
  flag to the existing byte-offset form when it is false (LLVM unswitches it, as it already does for the read-only
  flag), or route the inexact case through the existing slow `pycc_ext_nd_check` path if a simpler single form is
  preferred. Negative strides (`a[::-1]`) are exact multiples and stay correct with an arithmetic shift
  (`ashr exact`). Keep the `!tbaa` element tag and `align 1` on the access (data may be unaligned).
- Bounds checks, negative-index wrap, the writeable check and the IndexError arguments are untouched.

[P] (`ndgep.py` rewrites the 28 element GEPs of the `.pre.ll` exactly this way, assuming exact strides; `st2_e1.pre.ll`):
`pyfn_relax` **158.7M -> 47.2M Ir** (Rust 46.5M); kernel **7.44 -> 2.45 ms** (Rust 2.49 ms); same checksum.
Risk: medium-low (the non-multiple-stride case must be tested, it is the only way this can go wrong).
Tests: oracle tests on (a) contiguous arrays, (b) `a[::2]`, `a[::-1]`, `a.T` of a 2-D array (stride not equal to the
item size, exact), (c) a float64 field of a packed structured array, e.g.
`np.zeros(5, dtype=[('p','u1'),('x','<f8')])['x']` (stride 9: inexact path), (d) IndexError messages unchanged for
out-of-range `j+1`; a codegen test that the relax loop contains `addpd`.
The same change also affects `checksum` and every other typed-array loop.

---

## 5. prefix_sum_np  (kernel: `pyfn_prefix_sums` 270.0M + `pyfn_running_max` 210.3M vs Rust ~83M; 29.1 ms vs 13.9 ms)

[M] 10M elements each: prefix_sums 27 Ir/element, running_max 21; Rust 2.75 and ~5.5 (unrolled x4, no bounds
checks because everything is inlined into `main` and all three vectors have the same known length).
[P] ST1's GEP change makes no difference here (240.0M/190.3M before and after): these loops are not vectorizable
(loop-carried `acc`/`best`), the cost is the integer representation.

### P1. `acc` and `best` live as tagged 63-bit words; every element is tagged on load and untagged on store

Evidence, prefix_sums fast path (`cgi.prefix_sum_np.pycc`):

```
cmp %r8,%r13; jae            ; out[i] bounds
mov (%rbp),%rax              ; xs[i]
mov; add %rax,%rdi; seto %dl ; 2*e with 63-bit overflow flag
add %r12,%rdi; seto %cl      ; acc + 2e with overflow flag
test $1,%r12b; je            ; is acc a smallint?
test %dl,%dl; jne; test %cl,%cl; jne
test $1,%dil; je             ; is the new acc a smallint? (again, for the store)
mov; sar $1; mov %rax,(%rbx) ; untag, store
inc; add; add; mov; cmp; jl
```

running_max: `best` is tag-tested and untagged twice per iteration (once for the compare, once for the store).
Source: `crates/pycc_codegen/src/int_fast.rs::emit_int_addsub_i64` (the `raw_overflow`/`raw_fast` flags),
`emit_int_compare_i64`, `crates/pycc_codegen/src/ndarray/element.rs::untag_word` (`nd_int_value_*` blocks) and
`ndarray/mod.rs::emit_nd_raw_i64`. These are already the per-operation fast paths; what is missing is a
representation in which an `int` local that only ever meets int64 data stays a raw `i64`.
`int_range.rs` cannot help: an int64 element does not fit the smallint range, so it has no range.

Fix (L): **i64-carried int locals.** A function-level analysis next to `int_range.rs::IntRanges` selects `int`
locals whose every binding is: an `i64`-fitting literal, an integer ndarray element, another such local, or
`a + b` / `a - b` / `a * b` over those. Such a local gets two entry-block slots: `raw: i64` and `big: i64` word,
with the invariant "`big == 0` means the value is `raw`; otherwise the value is the encoded word `big`".
- `acc += xs[i]`: if `big == 0`: `sadd.with.overflow(raw, e)`; no overflow -> store `raw`; overflow ->
  `big = pycc_rt_int_add(pycc_rt_int_from_i64(raw), pycc_rt_int_from_i64(e))`. If `big != 0`: today's code on `big`.
- `out[i] = acc`: `big == 0` -> store `raw` directly (always fits int64: no check); else today's `untag_word`
  path, which raises OverflowError exactly as now.
- `xs[i] > best`, `best = xs[i]`: raw compare / raw store with `big` left 0.
- any other read: materialize `big == 0 ? encode(raw) : big` (`encode` = today's smallint tag or
  `pycc_rt_int_from_i64` beyond 62 bits) and treat it as an ordinary fresh `int` word; release `big` like any
  bigint slot in the epilogue and on rebinding.
- For a local with no arithmetic binding (running_max's `best`) `big` is never written, mem2reg makes it the
  constant 0 and every mode test folds away: the loop becomes `load; cmp; cmov/jle; store`.
Soundness: Python `int` semantics are kept exactly, only the representation changes; overflow of the `i64` add
still produces the bigint, and the IndexError/OverflowError/read-only checks are untouched.
Estimate [I]: prefix_sums 24-27 -> ~13 Ir/element (`test big; jne; load; add; jo; store` + bounds + loop),
running_max 19-21 -> ~10; kernel ~480M -> ~230M Ir; wall from 2.1x to roughly 1.2-1.4x Rust. Not prototyped.
Risk: medium-high (new storage class through `StorageSlot`, exception edges, generators/closures must be excluded
like `tagged_locals.rs` does). Tests: oracle tests with int64 arrays whose prefix sum crosses 2^62, 2^63
(OverflowError on the store, same message as CPython+numpy), negative totals, `best` printed after the loop,
the local captured by a closure (must not be selected).

Cheaper partial step (S) [I]: in `emit_int_addsub_i64` the two overflow flags are OR-ed, which makes x86 emit
`seto` + `test` twice instead of `jo`; my attempt to split them into separate branches in IR was re-merged by
SimplifyCFG (`ps_e1.ll`), so this needs a formulation with a single flag (e.g. range-check `e` once with
`(e + 2^61) u< 2^62` and then one `sadd.with.overflow`) - at most ~4 Ir/element, do it only if P1 is not scheduled.

**Inherent** here: the `out[i]` bounds check (2 Ir/element; `len(xs)` and `out.shape[0]` are unrelated in Python,
Rust only avoids it because the twin's three vectors are visibly the same length after inlining) and the `jo`
(1 Ir/element). A quick try of LLVM's `irce` pass after `default<O3>` did not remove the check; not pursued.

---

## 6. Cross-cutting items (small, all [I] unless noted)

**X1. Pending-exception test after a call to a user function** (spectral: 2 Ir/iteration, and it is a memory read
LLVM must assume the cold runtime calls can change). `direct_call.rs`/`user_call.rs` test the global
`pycc_rt_exc_pending` after every call that can raise, even when the callee was inlined. Robust fix (M): internal
(non-exported) compiled functions return `{value, i1 raised}` (or the status in a second return register) and the
caller branches on that; after inlining LLVM threads the fast path past the test, and a non-inlined call tests a
register instead of loading a global. The cheap alternative (an `llvm.assume(exc_pending == 0)` on the callee's
normal-return path) does not work here: the shared epilogue contains conditional `pycc_rt_bigint_release` calls
that LLVM must assume clobber the flag.

**X2. Runtime declarations carry no attributes** (`declare i64 @pycc_rt_int_add(i64, i64) local_unnamed_addr`, no
`nounwind`, no `memory(...)`; see the `declare` list in `spectral_norm.ll`), and list/instance pointers carry no
`dereferenceable`. Consequences seen: list length and data pointer reloaded every iteration in spectral_norm and
nbody; `b.x/b.y/b.z/b.m` not hoisted in nbody. Fix (S-M) in `crates/pycc_codegen/src/rt_fns/declare.rs` and
`tbaa.rs`: (a) `nounwind` on every runtime declaration (Rust `extern "C"` aborts instead of unwinding - verify the
panic strategy of `pycc_rt`); (b) put a `!tbaa` access tag on *calls* to the arithmetic-only runtime functions
(`pycc_rt_int_*`, `pycc_rt_bigint_retain/release`, `pycc_rt_int_to_float`, `pycc_rt_float_*`, `pycc_rt_math_*`):
a tag `"pycc rt arith"` that is the parent of `"pycc exc pending"` and a sibling of the list/slot tags, so LLVM
knows such a call may set the exception flag but cannot change a list header or an instance slot (LLVM's
TypeBasedAA honors `!tbaa` on call sites; must be verified with a small IR test before relying on it, and must not
be put on any function that can run Python code or free/resize a container); (c) mark `list`/instance parameters
`nonnull dereferenceable(16)` / `(40)`. Sound as long as the caller's frame owns the object for the whole call, which
is the existing calling convention. Expected: <= 3 Ir/iteration in spectral_norm, <= 4 Ir/pair in nbody, no wall
time on these benchmarks; more valuable on code with real calls in loops.

**X3. Code size**: `pyfn_relax` is 1804 lines of optimized IR for a 2-line loop nest (generic/smallint versions of
both loops x unswitched x peeled x vector+scalar), `pyfn_mul_av` 1489. Not a speed problem in these benchmarks
(no I1 pressure in a single hot loop) but relevant to `docs/design/compile-little.md`.

## 7. What is inherent to Python semantics (quantified)

| program | inherent Ir | what |
|---|---|---|
| nbody | ~25M (4% of pycc's total) + the `pow` semantics of `** 0.5` (~203M, removable only by writing `math.sqrt`) | IndexError check on `bodies[j]` 2 Ir/pair, ZeroDivisionError check 3 Ir/pair; possible aliasing of `b` and `c` costs nothing extra vs Rust |
| spectral_norm | ~32M (13%) | IndexError check on `v[j]` 2, ZeroDivisionError 2, bigint overflow `jo` 1 per iteration |
| mandelbrot | ~13M (4%) | overflow check on `n += 1` |
| stencil2d | ~0 after ST1 | the bounds checks are absorbed into the vector trip count |
| prefix_sum_np | ~60M | bounds check on `out[i]` (2) and overflow `jo` (1) per element |

None of the inherent items costs measurable wall time on these loops; after ST1, S1 and N1 (with `math.sqrt` in the
source) the expected wall ratios are: stencil2d ~1.0x, spectral_norm ~1.08x, nbody ~1.15x, mandelbrot 1.0x, and
prefix_sum_np stays ~2.1x until P1.
