# Strict mode vs real typed Python: what stops it today

Compiler: `target/release/pycc` as found (no rebuild), CPython 3.15.0b4 venv,
mypy 2.5.0. All work files: `docs/design/typed-code/prototypes/strict/`
(`pk/` package copies, `out/<pkg>/build.txt` raw output, `feat/` probes, `peel/` rewritten copies,
`run.py`, `agg.py`, `rank.py`, `scan.py`). Nothing in the repo was touched.

## 0. Bottom line

- **0 of 12 packages compile strict.** 55 of 160 modules build, and those are `__init__`, `_version`
  and pure data-table modules (35 of the 55 are wcwidth tables). No module with real logic builds.
- **No top-5 or top-10 list of fixes makes any package compile.** The first failing pass shows 35
  distinct causes; clearing the 10 most widespread only makes tomli and tomli_w *pass that first
  pass*, and both then fail in the next layers (peeled by hand, section 4).
- Three limits are **structural, not missing features**, and each alone blocks all 12 packages:
  1. the strict `--ext` boundary cannot carry `list`/`dict`/`set`/`T | None`/unions in a public
     signature (C0003) -- 18-85% of public functions per package (365 of 729 overall) have such a signature;
  2. the standard library is untyped to the compiler: every stdlib call returns opaque `object`,
     which does not flow into `str`/`int` positions (T0021/T0022/T0025);
  3. the type lattice has only `T | None` and `int | float`: no general union, and `Optional` is not
     first-class inside tuples, dicts, attributes.
- Diagnostics are reported **for the first failing pass only** (`src/frontend.rs`,
  `FrontendFailure::Compile`), so every count below is a lower bound; the type-check layer is hidden
  behind HIR-lowering errors in all 12 packages.

## 1. Method (measured vs inferred)

Measured:
- sdists fetched from PyPI by URL + sha256 (no setup scripts run), package dir copied alone.
- `mypy --strict` per package.
- strict build: `pycc build <pkg> --ext --select all -o <out>` from the package's parent dir
  (`bench/package_check.py`'s invocation minus `--non-strict`). Diagnostics parsed from the build
  output and deduplicated by (file, line, col, code, message). `pycc check <file>` was also run per
  file but reports fewer (it stops at the first failing module of the import closure), so the build
  output is the source of the counts.
- 85 single-feature probe modules, all `mypy --strict` clean, each built strict `--ext` and
  `pycc check`ed natively (`feat/p/*.py`, results `feat/res.tsv`); 153 one-expression probes of
  str/list/dict/builtin methods (`feat/m/`); 24 boundary/stdlib probes (`feat/q/`).
- AST scan of the 12 packages for the probed constructs (`scan.py`, `scan.json`).
- Manual peel of tomli_w and of iniconfig's parser core: rewrite each refused construct and rebuild.
- Corpus: `python3 bench/corpus.py --flags "" --show-errors`.

Inferred (not measured): which hidden-layer causes hit packages I did not peel (from probe result x
AST prevalence); effort/"structural" judgements; everything in section 6 about fix order.

## 2. Per-package table (strict `--ext`, first failing pass)

| package | files | LOC | functions (classes) | mypy --strict errors | unique diagnostics | modules built | compiles |
|---|---|---|---|---|---|---|---|
| tomli 2.5.0 | 4 | 938 | 40 (5) | 0 | 55 | 1/4 | no |
| tomli_w 1.2.0 | 2 | 233 | 12 (1) | 4 (type-arg) | 5 | 1/2 | no |
| packaging 26.4 | 22 | 13658 | 511 (83) | 4 (unused-ignore) | 193 | 1/22 | no |
| idna 3.22 | 10 | 20518 | 52 (9) | 1 (override) | 27 | 3/10 | no |
| h11 0.16.0 (tests dir removed) | 11 | 2568 | 95 (38) | 13 | 61 | 1/11 | no |
| humanize 4.17.0 | 7 | 1761 | 37 (1) | 0 | 39 | 1/7 | no |
| iniconfig 2.3.1 | 4 | 449 | 30 (4) | 0 | 10 | 0/4 | no |
| markupsafe 3.0.4 | 2 | 414 | 54 (5) | 0 | 12 | 1/2 | no |
| itsdangerous 2.2.0 | 8 | 1199 | 62 (18) | 1 (unused-ignore) | 24 | 0/8 | no |
| semver 3.2.2 | 7 | 1720 | 69 (1) | 32 (untyped defs) | 30 | 2/7 | no |
| wcwidth 0.9.6 | 52 | 59321 | 97 (16) | 0 | 59 | 35/52 | no |
| pathspec 1.1.1 | 31 | 4459 | 105 (27) | 91 (optional deps, ignores) | 72 | 9/31 | no |
| **total** | 160 | | 1164 | | **587** | 55/160 | **0/12** |

No panic, crash or timeout in any run (category e "panic": 0). Rejected candidates: cachetools,
textdistance, sortedcontainers (not annotated: 167/221 mypy errors or no hints), more-itertools
(types live in `.pyi` stubs, the `.py` is untyped).

Category (d), "mypy --strict also rejects": effectively 0 of the 587. Where a pycc diagnostic and a
mypy error share a line (14 lines) the reasons differ. Missing-annotation refusals (T0001) never
surfaced because the pass that emits them is not reached.

## 3. Causes at the first failing pass, ranked by packages affected

Counts are unique diagnostics / packages (of 12). Category: (a) language feature, (b) stdlib,
(c) type system, (e) compiler bug. Code location is where the message is produced.

| # | cause | cat | n | pkgs | minimal example | produced in |
|---|---|---|---|---|---|---|
| 1 | general union `X \| Y`, `Union[...]` | c | 88 | 10 | `tomli_w/_writer.py:156` `obj: tuple \| list` -> T0048 | `crates/pycc_hir/src/func/union.rs` `general_union` |
| 2 | qualified name as annotation or base: `t.Any`, `re.Match[str]`, `os.PathLike[str]`, `class C(enum.Enum)`, `class C(t.NamedTuple)` | c/a | 68 | 10 | `humanize/i18n.py:44` -> C0001 "only a bare name type annotation"; `h11/_headers.py:77` "a base class must be a bare name"; `tomli/_re.py:59` "subscripted annotation's base must be a bare class name" | `pycc_hir/src/func/annotation.rs:381,870` (`annotation_to_ty`), `pycc_hir/src/import/type_alias.rs:150`, `pycc_hir/src/class/generic_base.rs:111` |
| 3 | module-level type aliases (`Pos = int`, `Key = tuple[str, ...]`, `NumberOrString = float \| str`, `ParseFloat = Callable[[str], Any]`) and names of classes that failed to lower (cascade) | c | 104 | 8 | `tomli/_parser.py:522` -> C0001 "type annotation `Pos` is not supported yet"; `tomli/_types.py:8` T0021 "name `Callable` is not defined" | prefix const in `pycc_hir/src/module/poison.rs:230`; alias resolution `pycc_hir/src/import/type_alias.rs` |
| 4 | value typed `object`/`Any` used where a type is needed (stdlib result, `__version__` import, `list[Any]` element) | c/b | 7 | 7 | `h11/__init__.py:35` `"python-h11/" + __version__` -> T0021 `str` + `object`; `humanize/lists.py:36` T0022 | `pycc_types` (binop.rs, stmt_check*.rs) |
| 5 | `Optional[T]` beyond the supported inners / inside containers and attributes | c | 27 | 6 | `iniconfig/_parse.py:105` `-> tuple[str \| None, str \| None]` -> T0039; `h11/_readers.py:214` T0049 `Optional[object]`; `pathspec/pattern.py:48` "cannot establish an attribute of type `bool \| None`" | `pycc_hir/src/func/union.rs:110` `optional_of`; `pycc_hir/src/container.rs:53,225,242`; `pycc_hir/src/class/init_slot.rs:405` |
| 6 | stdlib ABC / class names as annotations: `Sequence`, `Mapping`, `Collection`, `AbstractSet`, `IO`, `Decimal`, `Path`, `TypeGuard`, `Never` | b/c | 33 | 5 | `packaging/_manylinux.py:69` -> C0001 "type annotation `Sequence` is not supported yet" | same as #3 (`annotation_to_ty`) |
| 7 | function decorators other than `cache`/`lru_cache`/property/static/classmethod: user decorators, `functools.wraps`, `deprecated`, `override`, `contextmanager`, `cached_property` | a | 27 | 5 | `h11/_headers.py:135`, `semver/version.py` (14x) -> C0001 | `pycc_hir/src/func.rs:59` |
| 8 | `Final`, `Final[T]` | c | 21 | 4 | `iniconfig/_parse.py:8` `UTF8_BOM: Final = ...` -> C0001 | `annotation_to_ty` |
| 9 | `Literal[...]` | c | 13 | 4 | `idna/core.py:7` -> C0002 "module `typing` has no importable symbol named `Literal`" | `pycc_hir/src/import.rs:616`, symbol table `crates/pycc_std/src/lib.rs` |
| 10 | bounded / constrained `TypeVar` | c | 12 | 4 | `pathspec/_typing.py:26` -> C0001 "only the plain `F = TypeVar("F")` form" | `pycc_hir/src/module/type_var.rs` |
| 11 | other `typing` symbols: `NoReturn`, `IO`, `NewType`, `AnyStr`, `SupportsIndex`, `Collection`, `Sequence` (from `typing`) | c | 10 | 4 | `h11/_headers.py:2` -> C0002 | `pycc_hir/src/import.rs:616` |
| 12 | exception classes: base outside the modelled set (`UnicodeError`), user `__str__`/`__init__`, `ExceptionGroup`/`RecursionError` re-export | a | 6 | 4 | `idna/core.py:71` "inherits from unknown class `UnicodeError`"; `itsdangerous/exc.py:7` "does not materialize an instance of a user-defined exception class yet" | `pycc_hir/src/class/mro.rs`, `pycc_hir/src/class/exception_dunders.rs:128`, `pycc_types/src/exception.rs:88,867` |
| 13 | `NotImplemented` outside `return NotImplemented` in a comparison dunder | a | 6 | 4 | `markupsafe/__init__.py:140` (`__add__`/`__radd__`) -> C0001 | `pycc_hir/src/not_implemented.rs:101` |
| 14 | `type[C]`, `typing.Type`, class objects as values, `class Sentinel(type)` | c | 20 | 3 | `packaging/pylock.py:171`; `h11/_util.py:107` | `annotation_to_ty`; `pycc_hir/src/class/mro.rs` |
| 15 | `bytes` (annotation and literal) | b | 17 | 3 | `h11/_receivebuffer.py:44` -> C0001 "a bytes literal"; `h11/_readers.py:43` "type annotation `bytes`" | `crates/pycc_ast/src/lib.rs:188` + `pycc_hir/src/expr.rs:1013`; `annotation_to_ty` |
| 16 | `@dataclass(...)` with options (seen: `init=False`, `kw_only=True`, `slots=True`; bare and `frozen=True` work) | a | 13 | 3 | `h11/_events.py:40` | `pycc_hir/src/class/decorators.rs:151` |
| 17 | `import` inside a function / under `try`/`if`; `from x import *` | a | 7 | 3 | `humanize/number.py:583`; `h11/_state.py:115` | `pycc_hir/src/stmt/unsupported.rs:37,42` |
| 18 | containers holding `object` or tuples with an `object`/Optional element | c | 7 | 3 | `packaging/direct_url.py:47` T0034 `list[tuple[str, object]]`; `tomli/_re.py:98` T0036 from `@lru_cache` key | `pycc_hir/src/container.rs:225,242` |
| 19 | `NamedTuple` | c | 7 | 3 | `iniconfig/_parse.py:3` -> C0002 | `pycc_hir/src/import.rs:616` |
| 20 | class attribute typed non-scalar or declared without value (`path: Final[str]`, `NAMES: ClassVar[tuple[str, ...]]`), `self.x = <tuple>` | c | 4 | 3 | `iniconfig/exceptions.py:5`; `semver/version.py:117` | `pycc_hir/src/class/attr_initializer.rs:282`, `attrs.rs:1028`, `init_slot.rs:405` |
| 21 | `@overload` | c | 3 | 3 | `iniconfig/__init__.py:11` -> C0002 | `pycc_hir/src/import.rs:616` |
| 22 | rebinding an imported name (`try: from typing import override / except: def override`, optional C-extension fallback) | a | 25 | 2 | `wcwidth/__init__.py:85`; `pathspec/pattern.py:18` | `pycc_hir/src/import/shadow.rs:147`, `pycc_hir/src/import.rs:803` |
| 23 | `metaclass=` / class keywords | a | 17 | 2 | `h11/_state.py:147` | `pycc_hir/src/class/generic_base.rs:67` |
| 24 | class decorators (`total_ordering`, custom) | a | 16 | 2 | `humanize/time.py:32` | `pycc_hir/src/class/decorators.rs:144,156` |
| 25 | class inheriting a class from another module of the package that failed (cascade) | - | 11 | 2 | `itsdangerous/timed.py:22` | `pycc_hir/src/module/poison.rs:233` |
| 26 | `def`/`class` under `if`/`try` at module level; `if TYPE_CHECKING:` in a class body | a | 3 | 2 | `packaging/version.py:37,137` | `pycc_hir/src/stmt/unsupported.rs:29` |
| 27 | builtins `globals`, `getattr` | b | 2 | 2 | `h11/_abnf.py:57` | `pycc_types/src/exception.rs:584` |
| 28 | **bug**: dict display whose values are tuple literals of different lengths is refused even under an explicit `dict[str, tuple[tuple[int, int], ...]]` annotation | e | 2 | 2 | `wcwidth/table_overrides.py:10`, `idna/idnadata.py:5` -> T0035 | `pycc_types` (dict display check) |
| 29 | `with` statement | a | 3 | 1 | `packaging/_parser.py:222` | `crates/pycc_ast/src/lib.rs:144` + `stmt/unsupported.rs:51` |
| 30 | **bug**: `@lru_cache` on a function returning `tuple[int, ...]` leaks its own `_pycc_cache__...: object` slot into a T0025 | e | 1 | 1 | `wcwidth/_wcwidth.py:80` | lru_cache desugar (`crates/pycc_ast/src/desugar/`) |
| 31-35 | `lambda` as a value; generator expression as a method argument; string annotation in some positions; bare `Callable`; `TypedDict` | a/c | 7 | 1 each | `wcwidth/_wcswidth.py:102`; `packaging/ranges.py:844`; `packaging/_parser.py:97`; `wcwidth/_clip.py:29`; `packaging/licenses/_spdx.py:3` | `pycc_hir/src/expr.rs:1013`, `annotation.rs:870`, `import.rs:616` |

By category (unique diagnostics, my bucketing): type system (c) about 420, language feature (a)
about 130, stdlib (b) about 20 (55 if stdlib names used as annotations are counted here), cascades
11, compiler bug (e) 3, mypy-also-rejects (d) 0, panics 0.

## 4. Hidden layers (what appears after the first pass is cleared)

### 4.1 Probe matrix: 85 typed, mypy-clean feature modules

- 18 build strict `--ext`: Protocol, property + setter, classmethod/staticmethod, `__slots__`,
  `@dataclass(frozen=True)`, nested def/closure, `*args/**kwargs`, kw-only/pos-only, `yield from`,
  `raise ... from`, module-level constant tuples/dicts, `global`, `sys.version_info` branch,
  PEP 695 `type X = int`, frozenset/tuple from a generator, a `Callable` attribute, `Any`
  pass-through.
- 8 more pass native `pycc check` but fail only at the `--ext` boundary (C0003): everything whose
  public function takes or returns `list`/`dict`/`str | None`/`Callable`.
- 59 fail in both modes. Besides the causes of section 3, new ones found only by probing:

| cause | cat | probe result | produced in |
|---|---|---|---|
| **C0003: strict `--ext` cannot export a public function/method whose parameter or return is `list[T]`, `dict[K, V]`, `set[T]`, `tuple[int, str]`, `T \| None`, `Callable`** (only scalars, `str`, objects, own class instances, scalar tuples, `tuple[str, ...]` cross) | c | `def f(xs: list[int]) -> int: return len(xs)` fails; so does `-> list[str]`, `-> dict[str, int]`, `x: int \| None = None` | `src/ext_build/carrier.rs:499` `capability_gap`, matrix in `boundary_carrier`/`carries_param` |
| stdlib calls return `object`; no typed signature for `re`, `datetime`, `pathlib`, `collections.abc` generics | b/c | `a: str = m.group(1)` -> T0025; `return d.isoformat()` -> T0022; `d + timedelta(days=n)` -> T0021; `for k, v in m.items(): t += v` on `Mapping[str, int]` -> T0021 | `pycc_types/src/foreign.rs`, `crates/pycc_std/src/lib.rs` (943 lines: the whole typed stdlib surface) |
| iterating / comprehending over an `object` after `isinstance(o, list)`; no narrowing of `object` to a container | c | `for x in o:` -> I0404 | `pycc_types/src/foreign.rs:564` |
| user exception instances: `except E as e`, `e.attr`, own `__init__` or `super().__init__` | a | 3 probes fail (C0001) | `pycc_types/src/exception.rs:88,867`, `pycc_types/src/class/super_call.rs:232` |
| generic functions/classes over containers: `def first(xs: list[T]) -> T`, `Box(Generic[T]).get()` returns `object` | c | T0042 / T0021 | `pycc_types/src/generic_reject.rs:92`, `pycc_hir/src/func/container_annotation.rs:173` |
| `self.x: list[str] \| None = None`, `self.nxt: Node \| None` | c | T0003 "cannot be inferred from the value `__init__` first assigns" | `pycc_types/src/empty_container/attr_slot.rs:440` |
| container protocol dunders: `len(obj)` with `__len__`, `iter()`, `__iter__` | a | T0033, C0001 `iter` | `pycc_types/src/builtin_call.rs` |
| `__eq__` returning `NotImplemented` typed `bool` | c | "comparison dunder pycc calls must return `bool`" | `pycc_types/src/compare_chain.rs:323` |
| empty literal as an argument (`d.setdefault("a", [])`), `literals = []` then `.append` | c | T0003 | `pycc_types/src/empty_container/diagnostics.rs:12` |
| narrowing inside a conditional expression (`0 if x is None else len(x)`), `None if c else "a"` | c | T0033 / T0021 "no common type" | `pycc_types/src/if_exp.rs`, `narrow.rs` |
| also refused: `async def`, `Self`, `ParamSpec`, `TypedDict`, subclassing `str`/`dict`, `enum.IntFlag`, `hasattr`, `pow`, `type()`, `id()`, `open()` | a/b/c | one probe each | HIR lowering / `pycc_types/src/exception.rs:584` |

### 4.2 Method coverage (153 one-expression probes, native check)

110 pass. The 43 that fail: `str.partition/rpartition/rsplit/splitlines(True)/startswith(tuple)/
isidentifier/replace(a,b,n)/rjust(w, fill)/removeprefix/removesuffix/casefold/title/capitalize/
expandtabs/translate/encode/isascii/isprintable`, `ascii`, `min(default=)`, `dict.fromkeys`, `pow`,
`id`, `type`, `iter`, `next`, `callable`, `print(file=)`, `open`, everything `bytes`/`bytearray`/
`memoryview`, `slice`, `int.bit_length/to_bytes/from_bytes`, `float.is_integer`, `range(n)[i]`.
The refusal text for a missing str method is the misleading T0043 "cannot call a method on `str`: it
is not a class instance" (`crates/pycc_types/src/class.rs:210`); methods are tabled in
`crates/pycc_hir/src/builtins/methods.rs`.

### 4.3 How common the hidden causes are in the 12 packages (AST scan)

| construct (refused per probes) | packages with it | occurrences |
|---|---|---|
| public function/method with a container, Optional, union, bytes or Callable in its signature (C0003; slight overcount: `tuple[str, ...]` does cross) | 12 | 365 of 729 public functions |
| unsupported `str` method call | 12 | 107 (`encode`/`decode` 46) |
| `isinstance` dispatch (often on `object`/`Any`) | 11 | 312 |
| `Any` in a signature | 10 | 122 functions |
| `Optional` in a signature / annotated assignment | 10 / 9 | 259 / 183 |
| `super()` calls | 8 | 81 |
| `except ... as e` | 8 | 64 |
| generator expressions | 8 | 87 |
| `re.` calls | 7 | 82 |
| `bytes` in a signature | 7 | 119 functions |
| exception classes (with methods) | 7 (7) | 40 (18) |
| `type(x)` | 7 | 55 |
| `hasattr` / `getattr` | 6 / 5 | 16 / 15 |
| `import` inside a function | 6 | 26 |
| `@overload` | 5 | 37 |
| `property` | 5 | 64 |
| stdlib modules imported: collections(.abc) 11 pkgs, re 7, warnings 7, functools 6, sys 6, os 6, datetime 5, importlib 5, dataclasses 4, enum 3, bisect/pathlib/operator/types/itertools 3 each | | |

### 4.4 Peels (measured)

tomli_w (233 lines, one module). Rewrites needed in order, each uncovered by the next build:
`Final` removed -> `IO[bytes]`, `Decimal`, `tuple | list` replaced by `object`/`Any` ->
`list[tuple[str, Any, bool]]` (T0034) -> generator expression passed to `list.extend` (C0001) ->
`id()` (C0001) -> `MappingProxyType({...})[c]` is `object` (T0021) -> `ARRAY_TYPES = (list, tuple)`
"name `list` is not defined" (T0021) -> then the type-check pass reports 9 at once:
`str.encode`, `"".join(<generator function call>)`, `str.rjust(4, "0")` (all T0043), three I0404
(generator/`all()` over an `object`), `literals = []` (T0003), a `Mapping` key that is `object`
where `str` is expected (T0021), `type(x)` (C0001). Stopped there: the module is an
`isinstance` dispatcher over arbitrary objects; it needs causes 1-3 of section 5 to exist at all.

iniconfig `_parse.py` + `exceptions.py` (176 lines, no `Any`, no `isinstance`: the most static
code in the set). After removing `Final`, turning the `NamedTuple` into a `@dataclass` and deleting
the valueless class attributes, 4 diagnostics remain and none has a local rewrite:
`tuple[str | None, str | None]` return and `dict[tuple[str, str | None], int]` (T0039), a dataclass
field `str | None` (C0001 "cannot establish an attribute"), and the exception class's `__str__`
(C0001, user exception instances are not materialized).

## 5. Structural limits (design, not a missing table entry)

1. **Strict `--ext` boundary (C0003).** The strict export set is every public function and method,
   with no opt-out, and the boundary carries no typed container. Any typed library exposes
   `list[str]`/`dict[str, T]`/`T | None`. `--non-strict` sidesteps this through objects, which is why
   the same packages build there. Needs a boundary conversion (copy in/out, or a checked view) for
   every container/Optional/union type; this is the gate for all 12 packages.
2. **No type information for code the compiler does not compile.** Stdlib and third-party values
   are `object` and `object` is not assignable to anything, so `re`, `datetime`, `pathlib`, `os`,
   `Mapping[str, int].items()` all break typed code that mypy accepts through typeshed. Two possible
   designs: read typeshed stubs for signatures, or (cheaper, what mypyc does) insert a runtime-checked
   cast wherever an `object` flows into a declared type. Without one of them no package that imports
   `re` (7 of 12) can be strict.
3. **`Any` and `object` are opaque.** In `--ext` they are accepted as annotations but support only
   attribute access, calls, `len`, comparisons, scalar `isinstance`; no iteration, no narrowing to
   `list`/`dict`, and `list[object]` literals are refused (T0034). mypy `--strict` allows explicit
   `Any`; tomli, tomli_w, packaging, itsdangerous, markupsafe are built around it. In native (non-ext)
   strict, `Any` is T0002 outright.
4. **The union lattice.** `annotation_to_ty` has `Optional` as a special shape (payload + present
   bit for scalars, nullable pointer otherwise) and `int | float`; there is no tagged union. `X | Y`
   (88 first-pass hits, 12 of 12 packages in signatures) and Optional-inside-anything need a real
   sum type in `Ty`, HIR, MIR and codegen, plus isinstance narrowing over it.
5. **Annotations are resolved by spelling.** Bare names only; `t.Any`, `typing.Optional`,
   `re.Match[str]`, module-level aliases, `Final[...]`, string forward references in some positions,
   and re-bound imports all fail because there is no symbol-resolution step for annotation
   expressions. Causes 2, 3, 6, 8, 9, 11, 14, 19, 21 of section 3 (about 280 of 587 diagnostics)
   are this one design choice; a resolver that maps any annotation expression to a canonical type
   through the module's bindings would remove them together.
6. **Exceptions are not objects.** A user exception class cannot have `__init__`, `__str__`,
   attributes or be bound with `as`. 7 of 12 packages define exception classes, 18 with methods.
7. **One failing pass at a time.** Not a language limit, but it makes progress unmeasurable: after
   each fix the next layer appears. A "collect from all passes that can still run" mode (skip
   poisoned items, type-check the rest) is needed to track a burn-down on real packages.
8. **No `bytes`.** Not a design limit, but a whole missing type with its methods and the
   `str.encode`/`bytes.decode` bridge; 7 of 12 packages use it, h11/itsdangerous/idna are about it.

## 6. Ranking by "packages unblocked per fix", and what top-5 / top-10 buys

"Unblocked" has to be read as "no longer the blocker", since no single fix or small set completes a
package. Ordered by packages affected (first-pass measured + hidden-layer measured by scan):

| rank | fix | packages it is a blocker for | evidence |
|---|---|---|---|
| 1 | strict `--ext` boundary for containers / Optional / unions (limit 1) | 12 | scan: 365/729 public signatures; probes b1-b12 |
| 2 | annotation resolver: qualified names, aliases, `Final`, `Literal` (as its base type), typing/abc names, `type[C]`, forward strings (limit 5) | 12 | about 280 first-pass diagnostics |
| 3 | general unions + Optional as a first-class type everywhere (limit 4) | 12 | 115 first-pass diagnostics; unions in signatures of 12 |
| 4 | `object` -> typed flow (checked cast) and/or typeshed signatures for stdlib (limit 2) | 11 | 7 pkgs at first pass, `re`/`datetime`/`collections.abc` use in 11 |
| 5 | missing `str` methods + `type()`, `iter`/`next`, `id`, `open`, `hasattr`/`getattr` | 12 | scan: 107 str-method calls in 12 pkgs |
| 6 | usable `Any`/`object`: iteration, isinstance narrowing to containers, `list[object]` (limit 3) | 10 | `Any` in signatures of 10 pkgs |
| 7 | exception instances (limit 6) | 7-8 | 40 exception classes, 64 `except as` |
| 8 | `bytes`/`bytearray` | 7 | 119 signatures |
| 9 | decorators: user function decorators, `wraps`, `@overload` (erase), class decorators, `@dataclass` options | 8 | 27 + 16 + 13 + 3 first-pass |
| 10 | `NamedTuple`, bounded `TypeVar`, generic functions over containers | 6 | 7 + 12 first-pass, probes |
| 11+ | `with`, `import` in function, `metaclass=`, `NotImplemented` in arithmetic dunders, rebinding imports, container dunders (`__len__`/`__iter__`), `TypedDict`, `lambda` values, the two bugs (#28, #30) | 1-4 each | section 3 |

- **After the top 5:** no package compiles. Inferred closest: iniconfig's parser core (still needs
  7) and tomli (still needs 6, 9 for `lru_cache`/`re` details).
- **After the top 10:** inferred to compile: iniconfig, tomli, tomli_w, and humanize if two small
  items are added (`import` in a function, one class decorator). Not semver: beyond its 30
  diagnostics it has 19 unannotated functions (mypy `no-untyped-def`), which strict must refuse
  (category d, hidden today). Not markupsafe: `class Markup(str)` subclasses a builtin.
  Still blocked: h11 (`metaclass=`, `globals()`, sentinel
  `type` subclasses), packaging (24 first-pass causes incl. `with`, TypedDict, class-body
  statements), pathspec and wcwidth (rebinding imports for optional backends), idna (bug #28 on its
  data tables), itsdangerous (everything is `Any`/`bytes`/`t.`-qualified).
  This list is an inference from cause sets, not a measurement; items 1-4 and 6 are each multi-PR
  design work, not table entries.

Cheap wins that are independent of the design work (each a contained change): `Final`/`Final[T]`
erasure, `@overload` erasure, `Literal[...]` as its base type, `typing` re-exports of
`collections.abc` names, `NoReturn`/`Never`, `@dataclass` options seen in the packages
(`kw_only`, `slots`, `init=False`), the str-method table, bugs #28 and #30, and the T0043 message.

## 7. Corpus in strict mode

`bench/corpus.py --flags ""`: 191 pass, 0 wrong, 9 refused at compile time. mypy `--strict` rejects
8 of the 9 as well (the corpus is unannotated); only 049 is accepted by mypy.

| problem | pycc diagnostic | class |
|---|---|---|
| 016 | T0039 tuple element `int \| None` (`(i, last[c[i]], c[i])`) | (c) Optional inside a tuple; mypy also rejects the file |
| 049 | C0001 `chr` of an `object` (`input = sys.stdin.buffer.readline`) | (c) `Any` from a rebound builtin; the one row of DEVIATIONS "Strict refusals mypy accepts" |
| 056 | C0001 `set()` (`[set() for _ in range(n)]`; cause inferred: element type unknown) | (c) empty-container inference, worded as a missing builtin |
| 057 | C0001 `iter([...])` | (b) builtin missing |
| 100 | T0001 parameter needs an annotation | (d) |
| 123 | T0021 `[0] + [None] * n` | (c) `list[int \| None]` not inferred |
| 130 | C0001 `sum(inputdata[i])` (cause inferred: argument is not a list of numbers) | (c)/(b) |
| 184 | T0001 return annotation missing | (d) |
| 200 | T0021 `t \|= {set comprehension}` where `t` is a list | (d) a real type error |

The corpus result (95.5%) does not predict library code: the corpus is scripts over `int`/`list`/
`str`: competitive-programming scripts, not libraries with class hierarchies, unions, stdlib-typed
values and a public API (my reading of the corpus description, not a scan of it).
