# tomli: pycc-next vs mypyc — where the gap is and how to close it

**Headline:** pycc's tomli build runs 2.294M instructions per `loads()` against mypyc's 1.962M (+17%), and the whole gap is in pycc's own generated bodies and runtime helpers; pycc already spends less time inside CPython than mypyc does. Strict mode cannot build tomli today (about 20 distinct compiler gaps, none a real type error). A ranked list of six changes is estimated to save about 390K instructions against the 333K needed, so the margin is thin.

Investigation only: nothing in the repo was edited, built, committed or pushed. Everything is under `docs/design/typed-code/prototypes/tomli/`.

## Setup

- CPython 3.15.0b4 (uv), valgrind 3.22, `PYTHONHASHSEED=0`, existing `target/release/pycc`.
- mypy/mypyc 2.3.1 pinned by hash from `.github/competitor-requirements.txt`. mypyc also needs `typing-extensions` (from `.github/bench-requirements.txt`); without it `package_check.py --competitors` reports "does not compile: No module named 'typing_extensions'".
- pycc build: exactly `bench/package_check.py tomli --time --competitors` (profile build, `--ext --non-strict --release --profile`). Local pass 3 kept 18 functions: 16 in `_parser`, 2 in `_re`.
- mypyc build: `python -m mypyc tomli/*.py`, as `bench/competitors.py` does.
- Instruction counts are `(I(21 loads) - I(1 load)) / 20` with `--cache-sim=yes --branch-sim=yes --dump-instr=yes`.

## 1. Reproduction and breakdown (measured)

| per `loads()` | CPython | pycc | mypyc | pycc / mypyc |
|---|---|---|---|---|
| Instructions | 4,078,752 | 2,294,398 | 1,961,527 | 1.17x |
| I1 misses (32 KB sim) | 56,037 | 86,274 | 34,287 | 2.5x |
| Conditional mispredicts | 49,442 | 33,279 | 18,443 | 1.8x |
| Indirect mispredicts | 33,662 | 7,998 | 8,665 | 0.9x |
| D1 read misses | 9,297 | 5,507 | 2,944 | 1.9x |
| Wall, 100 loads (median of 15 interleaved) | 37.3 ms | 23.5 ms | 18.2 ms | 1.29x |
| Extension `.text` | n/a | 783 KB | 191 KB | 4.1x |
| Distinct instructions executed in the extension | n/a | 17,709 (96 KB of cache lines) | 7,339 (43 KB) | 2.4x |

The local wall ratio (1.29x) matches CI's (25.4 / 19.1 = 1.33x). pycc's 2.294M also matches `docs/design/selected-regions.md` section 5.7 (2.293M).

**Where the instructions are:**

| per `loads()` | pycc | mypyc | difference |
|---|---|---|---|
| Inside CPython (`python3.15`) | 1,164K | 1,359K | -195K |
| Compiled function bodies | 551K | 218K | +333K |
| The compiler's runtime helpers in the extension | 406K | 193K | +213K |
| libc and other | 173K | 192K | -19K |

- **pycc already beats mypyc on string scanning.** mypyc boxes each `src[pos]` into a one-character `str` and probes the frozenset: `_PySet_Contains` 127K, `PyUnicode_FromOrdinal` 80K, `CPyStr_GetItem` 109K, `PySequence_Contains` 28K. pycc's ASCII-mask loop does not.
- **pycc loses everything else.** Bodies cost 2.5x mypyc's and helpers 2.1x.

**Per function** (self instructions; calls counted with cProfile on the same document):

| function | calls | pycc per call | mypyc per call | pycc - mypyc total |
|---|---|---|---|---|
| `skip_chars` | 647 | 183 | 115 | +43.9K |
| `key_value_rule` (with its genexpr) | 73 | 768 | 195 | +41.8K |
| `parse_key` | 96 | 386 | 73 | +30.0K |
| `loads` | 1 | 38.8K | 10.3K | +28.5K |
| `parse_value` | 112 | 407 | 169 | +26.7K |
| `parse_key_value_pair` | 81 | 404 | 88 | +25.6K |
| `parse_key_part` | 105 | 282 | 63 | +23.0K |
| `Flags.is_` | 106 | 320 | 118 | +21.5K |
| `NestedDict.get_or_create_nest` | 96 | 265 | 70 | +18.8K |
| `skip_comment` | 228 | 120 | 41 | +18.1K |
| `skip_comments_and_array_ws` | 78 | 241 | 73 | +13.1K |
| others | | | | +42K |
| **sum** | | | | **+333K** |

The cost is a fixed 150-350 instructions per call, not the loops. `skip_chars` runs 13-19 instructions per character but about 130 of fixed cost per call.

**What the fixed cost is** (per-instruction listing of `parse_key_part` and `skip_chars`, `cg/pkp.txt`):

1. **A CPython frame per call.** 1,796 links per `loads()`, each about 45 instructions: 32 inline to fill and link the frame (with a runtime select on `pycc_ext_frames_v315`), a `PyThreadState_Get` call, 7 to unlink, and a position store per statement (one per loop iteration in `skip_chars`). mypyc links none. `Py_EnterRecursiveCall` adds 538 calls (10.8K self).
2. **Reference counts on arguments and globals.** 7,428 out-of-line `pycc_ext_obj_release_count` calls per `loads()`. The callee owns `src` and `chars`, so every call pays an incref at the caller and a check plus call in the callee. mypyc borrows arguments.
3. **Module constants read through the namespace on every use.** `BARE_KEY_CHARS` is read twice in `parse_key_part`: dict-version check, incref, frozenset type check, mask-cache probe, release. mypyc reads a `Final` as a C static.
4. **Polling and guards.** 2,791 loads of `pycc_rt_exc_pending_threads` (often two back to back), plus a region-intact flag and a function-pointer null test at each region call.
5. **Tag tests at scope exit** for values that might be heap ints (`test r14b,3; setne; test; sete; or; jne`, about six groups per function).

**Classes, attributes and methods** (`Output`, `Flags`, `NestedDict`):

| operation | pycc | mypyc |
|---|---|---|
| Attribute read (`out.flags`, `out.data`, `self._flags`, `Flags.FROZEN`) | 557 `pycc_ext_obj_getattr` calls, 69.6K inclusive | struct field loads and constants |
| `out.data.get_or_create_nest(...)` | about 455 instructions of dispatch around a 977-instruction body, 96 times | direct C call |
| `x in dict` | 428 `pycc_ext_obj_contains`, 155 each | `PyDict_Contains` directly, about 60-70 |
| `for k in key[:-1]` | generic iterator, about 61K including CPython's tuple iterator | index loop |
| `isinstance(value, (dict, list))` | 355 per call, 52 calls | type-flag test |
| Truth tests | 584 `pycc_ext_obj_truthy` calls, 12.4K | inline |

The dispatch for `get_or_create_nest` runs `pycc_ext_obj_call_loaded` → `pycc_fwd_direct` → `pycc_fwd_defaulted` (with a `__kwdefaults__` dict lookup) → wrapper → lift.

**The genexpr in `key_value_rule`** costs about 70K per `loads()`: `pycc_rt_gen_new` 16.4K, `gen_resume` 16.7K, `gen_decref` 17.9K, frame alloc and free 12.5K, resume body 6.5K. That is about 960 instructions for each of 73 calls, to yield zero items most of the time.

**Not a difference:** tuple returns (both use out-parameters or structs), exceptions (one `IndexError` per `loads()`), `startswith` and slicing (pycc is inline or cheaper), and regex, `int()` and dict building, which cost the same on both sides.

## 2. Strict mode

**tomli does not build in strict mode.** `pycc build tomli -o tomli/__init__ --ext --release` reports 57 errors on the unmodified source, all in annotation resolution. `mypy --strict tomli` reports "Success: no issues found in 4 source files", so none is a legitimate type error.

The checker reports in stages, so I patched a scratch copy for 16 rounds (`strict/r2` to `strict/r16`, each with its `build.log`) to expose what hides behind each stage. More may remain after round 16.

**On the unmodified source (57):**

| cause | count | example | code |
|---|---|---|---|
| Names imported under `if TYPE_CHECKING:` are not resolved in annotations | 31 (`Pos` 24, `ParseFloat` 5, `Key` 2) | `_parser.py:333` `def skip_chars(src: str, pos: Pos, ...)` | C0001 |
| Bare `Final` (inferred type) | 18 | `_parser.py:43` `MAX_INLINE_NESTING: Final = 400` | C0001 |
| General unions | 4 (a fifth appears later: `_re.py:59` `-> datetime \| date`) | `_parser.py:104` `msg: str \| type[DEPRECATED_DEFAULT]` | T0048 |
| Dotted subscripted annotation | 3 | `_re.py:59` `match: re.Match[str]` | C0001 |
| `typing.IO` | 1 | `_parser.py:152` `__fp: IO[bytes]` | C0001 |
| `typing.Callable` in an assignment-style alias | 1 | `_types.py:8` `ParseFloat = Callable[[str], Any]` | T0021 |

**Hidden behind those** (one example each; the count is what the stage reported, and it reports one per function):

| cause | count | example | code |
|---|---|---|---|
| Assignment-style aliases unsupported; a PEP 695 `type Pos = int` from another module resolves to `object` | 1 | `pos += 1`: "Add is not defined for object and int" | T0021 |
| Set element `tuple[tuple[str, ...], int]` | 1 | `_parser.py:246` `set[tuple[Key, int]]` | T0038 |
| `frozendict` (3.15 builtin) and its version-conditional import | 2 | `_parser.py:72` | C0001, T0041 |
| `X \| None` where X is a CPython class; `None` assigned to an `Any` local | 2 | `_re.py:84` `tz: tzinfo \| None` | T0049, T0023 |
| No `isinstance` narrowing of `Any` or unions | 2 | `lineno = doc.count("\n", 0, pos) + 1` after the `isinstance` checks | T0003, T0021 |
| Empty `set()` or `{}` where the target holds `Any` | 7 | `self.dict: dict[str, Any] = {}` | C0001, T0003 |
| `Any` is an opaque top type: not callable, not convertible to `str` or `int`, not storable in a tuple, not subscript-assignable, not iterable | 9 | `return pos + 1, array` with `list[Any]` | T0039, I0404, T0022, T0021, T0025 |
| A custom exception `__init__` with extra arguments | 4 reported, about 30 raise sites | `raise TOMLDecodeError("Invalid statement", src, pos)` | C0001 |
| An `Iterable[str]` parameter is typed as a `Generator` | 6 | `skip_chars(src, pos, TOML_WS)` | T0021, C0001 |
| `frozenset("lit") \| frozenset(...)` typed as `Generator` or `list[str]` (looks like a checker bug) | 3 | `_parser.py:63` | T0021 |
| `str.count(s, a, b)`, `int(s, 0)`, `type(x)`, `RecursionError`, `float` as a value, `is` on callables, `@lru_cache` | 7 | `parse_float: ParseFloat = float` | T0043, C0001, T0021, T0003 |
| A variable bound to two functions with different signatures | 1 | `parse_escapes = parse_basic_str_escape` | T0023 |
| The `--ext` boundary cannot carry a `frozenset` parameter or a `dict` return (seen on the kernel below) | 3 | `def loads(...) -> dict[...]` | C0003 |

**What strict would give, measured on a kernel.** `kernel/kern.py` is tomli's scanner path with `Any` removed: `skip_chars`, `skip_until`, `skip_comment`, `parse_key_part`, `parse_key`, `parse_value`, `parse_key_value_pair` and a `loads` returning `len(dict)`, with the helpers made private to avoid C0003. The same file was built four ways, on a 5,135-character document:

| build | instructions per call |
|---|---|
| CPython | 2,795,819 |
| pycc `--non-strict --select all` (generic bodies) | 2,352,391 |
| mypyc | 1,226,411 |
| **pycc strict** | **881,470** |

- Strict pycc is 28% under mypyc on typed scanning code.
- Strict bodies still carry the same fixed costs: `parse_key` 385 instructions per call against mypyc's 92, and `parse_key_part` 151 against 54. The listing (`kernel/pkp_strict.txt`) shows the same tag tests, triple pending-exception polls, global-init flag tests, and an incref/decref around every call.
- `ch in frozenset` in strict is a hash probe (`pycc_rt_set_contains`, 50 instructions), not the mask the region build uses.
- Strict containers are pycc's own runtime (`pycc_rt_str_decref` 43K, `release_word_into` 33K, `list::free_list` 33K), and the `str` argument is converted on entry (`from_utf8`, 4.4 instructions per byte).

A side finding: in a non-strict profile build of that kernel, a local annotation `char: str = src[pos]` makes the function fall back ("not compiled: T0025 cannot assign object to char: str"). Annotations currently hurt generic lifts.

**Conclusion for tomli.** Its values are `Any` and its result must be a CPython `dict`, so the representation that fits is mypyc's: native positions and characters, a borrowed `PyUnicode` source, CPython containers with typed direct C-API operations, and native classes. That is what the region path already approximates. Today's strict runtime would have to convert at the boundary and cannot hold `Any` in its containers. I would treat "typed" for packages like this as "annotations drive direct operations on CPython objects", and keep the own-runtime strict path for scalar-heavy code.

## 3. Ranked changes

The gap is 333K instructions per `loads()` (2,294K → 1,961K). Call counts and inclusive costs are measured; the savings are my estimates from them.

| # | change | est. saving | size | risk |
|---|---|---|---|---|
| 1 | Typed container operations | about 100K | M, splittable into S pieces | low |
| 2 | Native classes inside a region | about 90K | L | medium |
| 3 | Lazy frames for region copies | about 75K | M-L | medium-high |
| 4 | Inline a genexpr consumed by a `for` | about 60K | M | low |
| 5 | Borrowed arguments and inline decref | about 35K | M | high |
| 6 | Region constants and one poll per call | about 30K | S-M | low-medium |
| | **sum** | **about 390K** | | |

All six land pycc near 1.90M, about 3% under mypyc. That is inside the error of my estimates, so each step needs re-measuring before the next (AGENTS.md's "target not met means rethink"). Changes 1, 4 and 6 are the cheap, low-risk 190K.

**1. Typed container operations from annotations and exact-type guards.**
- Root cause: `cont`, `key`, `nest` and `value` go through generic `pycc_ext_obj_*` helpers that re-dispatch on type.
- Evidence: `obj_contains` 428 calls, 66.5K; `get_iter` + `iter_next` 513 calls, 35K, plus 26K of CPython tuple-iterator code; `obj_isinstance` 52 × 355; `getslice_int` 178 × 127; `obj_truthy` 584 × 21; `pack_int`/`pack_bool` 545 calls, 22K; `obj_str_literal` 298 × 20; `obj_binop` 119 × 143.
- Fix: an index loop over an exact tuple; `PyDict_Contains` and `PySet_Contains` directly behind a type-pointer compare; `isinstance(x, (dict, list))` as `tp_flags` tests; an inline compare against `Py_True`/`Py_False`; string-literal pointers cached in a global.
- Where: `crates/pycc_codegen/src/fast_ops.rs`, `foreign_compare.rs`, `foreign_len.rs`, `foreign_slice.rs`, `object_tuple.rs`; `src/ext/module/object_index.c`, `object_protocols.c`, `object_ops.c`, `fast_ops.c`.
- Test: an oracle test per operation with a subclass that overrides `__contains__`, `__iter__` or `__bool__` to prove the fallback, plus a helper-call count in `Flags.is_`.

**2. Native classes inside a region.**
- Root cause: `Output`, `Flags` and `NestedDict` stay CPython classes, so every attribute and method goes through an inline cache and the forwarder chain.
- Evidence: 557 `obj_getattr` calls, 69.6K; `get_or_create_nest` dispatch about 44K (`pycc_fwd_defaulted` 11.9K self, `fwd_target`/`fwd_direct`/`fwd_call_in` 12K, wrapper 5.5K); the IC helpers `pycc_ext_ic_try` 20K, `ic_slot` 16K, `obj_load_method` 19K, `obj_call_method` 29K self.
- Fix: prove `type(out) is Output` once at region entry, as `src: str` is proven today; read attributes by guarded slot or dict offset; call a method that is a region member as a direct copy call; fold `Flags.FROZEN` (a `Final`) to a constant.
- Where: `src/fallback/regions.rs`, `crates/pycc_ast/src/desugar/specialize/`, `crates/pycc_mir/src/expr/call_lower.rs`, `crates/pycc_codegen/src/foreign_attr.rs`, `attr_slot.rs`, `direct_call.rs`; `src/ext/module/attr_cache.c`, `forward_call.c`, `regions.c`.
- Risk: monkeypatched methods and instance `__dict__` shadowing; the existing dict watcher and intact flag need to cover class dicts.
- Test: extend `tests/select_regions.rs` to rebind `Flags.is_`, set an instance attribute that shadows a method, and subclass `Output`, each checked against CPython.

**3. Lazy frames for region copies.**
- Root cause: every copy links a full CPython frame inline, though only compiled code calls it and the frame is looked at only if Python code runs underneath.
- Evidence: 1,796 links × about 45 instructions; `Py_EnterRecursiveCall` 538 calls.
- Fix: push two words (function info and position) on a per-thread shadow stack, and materialize real frames only on the slow paths that can run arbitrary Python. A smaller first step: link no frame in copies whose hot path never leaves compiled code (`skip_chars`, `skip_comment`, `parse_key_part`, `skip_comments_and_array_ws` are 1,058 of the 1,796), and link on their slow arm.
- Where: `crates/pycc_codegen/src/frames.rs` (`called_from_compiled`), `frames/inline.rs` (`link_frame`, `unlink_frame`), `frame_needs.rs`, `region_slow.rs`; `src/ext/module/frames.c`, `regions.c`.
- Risk: `sys._getframe`, `warnings.warn(stacklevel=)` and traceback fidelity.
- Test: `tests/v08_frames.rs` and `tests/select_regions.rs` (tracebacks through copies, `RecursionError` on a deep cycle), plus a callback that calls `sys._getframe(n)` under a frameless copy.

**4. Inline a generator expression consumed by a `for` in the same function.**
- Root cause: `relative_path_cont_keys = (... for i in range(1, len(key)))` allocates a generator object and frame and resumes through the runtime, 73 times.
- Evidence: the `pycc_rt_gen_*` costs listed in section 1, about 70K.
- Fix: when a genexpr is bound to a local that is used only as the iterable of one `for` and does not escape, lower it to the loop.
- Where: `crates/pycc_ast/src/desugar/comps.rs`, `ext_generators.rs`; `crates/pycc_mir/src/generator.rs`.
- Risk: evaluation order (the first iterable is evaluated at creation) and an exception raised between creation and the loop.
- Test: an oracle test with side effects in the iterable and the element expression, and a `break` in the loop.

**5. Borrowed arguments in region copies and an inline decref.**
- Root cause: copies own their object arguments, and release is an out-of-line call.
- Evidence: 7,428 `release_count` calls, about 52K with their call sites; visible in `skip_chars` (two releases per call for `src` and `chars`, which it never stores).
- Fix: pass parameters a copy never rebinds or stores as borrowed; inline `dec; jz slow`.
- Where: `crates/pycc_codegen/src/object_rc.rs`, `object_release.rs`, `operand_pin.rs`, `borrowed_locals.rs`, `user_call.rs`.
- Risk: use-after-free if a callee can drop the caller's last reference through a rebinding.
- Test: the existing `object_release_*_tests.rs` plus a `PYTHONMALLOC=debug` run of the tomli suite.

**6. Region constants and one exception poll per call.**
- Root cause: `Final`-style module constants are re-read, re-checked and re-counted on every use; the pending-exception word is loaded two or three times in a row; each region call tests the intact flag and a function pointer.
- Evidence: 2,791 poll loads; about 30 instructions per constant read, twice in `parse_key_part`, three times per `loads` loop iteration.
- Fix: read each watched constant (and its ASCII mask) once per copy activation; merge adjacent polls.
- Where: `crates/pycc_codegen/src/int_fast.rs` (line 767 on), `global_sync.rs`, `char_class.rs`, `direct_call.rs`; `src/ext/module/global_sync.c`.
- Test: rebind `tomli._parser.TOML_WS` between and during calls and compare with CPython.

**For the typed refocus**, the order I would unblock strict in, by how often each gap hits ordinary typed libraries:
1. Names imported under `if TYPE_CHECKING:` and module-level aliases (`crates/pycc_hir/src/stmt/type_checking.rs`, `func/annotation.rs`).
2. Bare `Final`.
3. `Any` as a usable boxed object in `--ext`: callable, storable in tuples and containers, narrowed by `isinstance` (`crates/pycc_types`, `crates/pycc_mir/src/object_narrow`).
4. General unions (`crates/pycc_hir/src/func/union.rs`).
5. Custom exception `__init__` (`crates/pycc_types/src/exception.rs`).
6. `dict`, `list` and `frozenset` across the `--ext` boundary.

## Measured versus inferred

- **Measured:** every instruction, miss and call count; per-function self costs; the wall medians; the strict diagnostics; the kernel's four builds.
- **Inferred:** the per-change savings; the split of the wall gap between instruction count and cache or branch effects; that nothing substantial hides behind round 16 of the strict patches.
- **Not done:** no compiler change was tried, so no saving is verified. The local profile selection (18 functions) may differ from CI's by a function or two.

## Files

All under `docs/design/typed-code/prototypes/tomli/`:

- `docs/design/typed-code/prototypes/tomli/report.md` (this report)
- `docs/design/typed-code/prototypes/tomli/run1.log` (the `package_check.py` run)
- `docs/design/typed-code/prototypes/tomli/keep/tomli/compiled/tomli/__init__.abi3.so` (pycc build)
- `docs/design/typed-code/prototypes/tomli/mypyc/` (mypyc build)
- `docs/design/typed-code/prototypes/tomli/mypyc-build-keep/build/__native_c787785866c7b801238d.c` (mypyc's generated C)
- `docs/design/typed-code/prototypes/tomli/cg/` (callgrind outputs; `pycc.self.txt`, `mypyc.self.txt`, `cpython.self.txt`, `pkp.txt`, `all_pyfn.txt`)
- `docs/design/typed-code/prototypes/tomli/strict/` (`build_pkg.log` for the unmodified source; `r2` … `r16` patched rounds; `round.sh`)
- `docs/design/typed-code/prototypes/tomli/kernel/` (`kern.py`, `kwork.py`, the four builds, `pkp_strict.txt`)
- Scripts: `diff.py` (per-function N=21 minus N=1), `instr.py` (per-instruction listing joined with objdump), `calls.py`, `callers.py`, `lines.py`, `work.py`, `speed.py`, all in `docs/design/typed-code/prototypes/tomli/`
