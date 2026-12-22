import re, pathlib, sys, collections, json
B = pathlib.Path(__file__).resolve().parent
TYPING_ABC = {"Sequence","Mapping","Collection","AbstractSet","IO","Iterable","MutableMapping","TypeGuard","Never","Decimal","Path","SplitResult"}
def bucket(code, msg, file, line, src):
    m = re.search(r"type annotation `(\w+)` is not supported yet", msg)
    if m:
        n = m[1]
        if n == "Final": return "Final"
        if n == "bytes": return "bytes type/literals"
        if n == "type": return "type[C] / class objects as values"
        if n == "Literal": return "Literal"
        if n in TYPING_ABC: return "stdlib ABC/class names as annotations (Sequence, Mapping, IO, Decimal, Path...)"
        return "type aliases / names of types that failed to lower (cascade)"
    if code == "T0048": return "general unions X | Y"
    if code == "T0049" or "| None`" in msg or "| None]" in msg: return "Optional[T] beyond scalars (in tuple/dict/attr, Optional[tuple|Callable|object])"
    if "a base class must be a bare name" in msg: return "qualified names (mod.X) as base class / annotation"
    if "got an attribute expression" in msg or "subscripted type annotation's base" in msg: return "qualified names (mod.X) as base class / annotation"
    if "function decorators" in msg or "decorators on protocol method" in msg: return "function decorators (user, wraps, deprecated, override, contextmanager, cached_property)"
    if "class decorators" in msg: return "class decorators (total_ordering, custom)"
    if "`@dataclass` with options" in msg: return "@dataclass(frozen/slots/...) options"
    if code == "C0002":
        s = re.search(r"named `(\w+)`", msg)[1]
        if s in ("Literal",): return "Literal"
        if s in ("NamedTuple",): return "NamedTuple"
        if s in ("overload",): return "@overload"
        if s in ("TypedDict",): return "TypedDict"
        if s in ("Type",): return "type[C] / class objects as values"
        return "other typing symbols (NoReturn, IO, NewType, AnyStr, SupportsIndex, Collection, Sequence)"
    if "NotImplemented" in msg: return "NotImplemented outside comparison dunders"
    if "bytes literal" in msg: return "bytes type/literals"
    if "keyword arguments in a class header" in msg: return "metaclass= / class keywords"
    if "constrained or bounded" in msg or "keyword call arguments" in msg or "is not a type variable" in msg: return "bounded/constrained TypeVar"
    if "`import` inside" in msg or "wildcard import" in msg: return "import inside function/block, import *"
    if "`with` statement" in msg: return "with statement"
    if "`lambda`" in msg: return "lambda"
    if "generator expression" in msg: return "generator expression in unsupported position"
    if "nested inside a function or block body" in msg or "class body statement must be" in msg: return "def/class under if/try block, statements in class body"
    if "inherits from unknown class" in msg:
        return "exceptions: builtin bases beyond the modelled set / user exception instances" if re.search(r"unknown class `(UnicodeError|\w*Exception|\w*Error)`", msg) else ("type[C] / class objects as values" if "`type`" in msg else "cross-module class inheritance cascade")
    if "exception class" in msg or "ExceptionGroup" in msg or "RecursionError" in msg or "with_traceback" in msg: return "exceptions: builtin bases beyond the modelled set / user exception instances"
    if "binding the CPython object" in msg or "bound both by a foreign" in msg: return "rebinding/shadowing imported names (override shim, optional C-ext fallback)"
    if "call to builtin" in msg: return "builtins: globals/getattr/..."
    if "class attribute" in msg or "cannot establish an attribute" in msg: return "class/instance attribute types beyond scalars (tuple, declared-without-value)"
    if "string literal" in msg: return "string (forward-ref) annotations in some positions"
    if "`Callable` is supported as" in msg: return "bare Callable / Callable[..., R]"
    if code in ("T0034", "T0036", "T0039"): return "containers of object/tuple-with-object (list[tuple[str, Any]], lru_cache key tuples)"
    if code == "T0035": return "BUG: heterogeneous-length tuple literals vs tuple[T, ...] in dict displays"
    if "_pycc_cache_" in msg: return "BUG: lru_cache on function returning tuple[int, ...]"
    if code in ("T0021", "T0022", "T0025", "T0026"): return "object/Any results flowing into typed positions (no stdlib/Any typing)"
    return "OTHER " + code + " " + msg[:60]
pk = collections.defaultdict(lambda: collections.defaultdict(list))
for d in sorted((B / "out").iterdir()):
    for f, l, c, code, msg in json.load(open(d / "bdiags.json")):
        pk[d.name][bucket(code, msg, f, l, None)].append((f, l, code, msg))
allb = collections.Counter(); npk = collections.Counter(); ex = {}
for p, bs in pk.items():
    for b, v in bs.items():
        allb[b] += len(v); npk[b] += 1; ex.setdefault(b, (p, v[0]))
print("== buckets (occurrences, packages)")
for b, n in sorted(allb.items(), key=lambda kv: (-npk[kv[0]], -kv[1])):
    p, e = ex[b]; print(f"{n:4} {npk[b]:2}pk  {b}\n        e.g. {e[0]}:{e[1]} [{e[2]}] {e[3][:110]}\n        pkgs: {','.join(sorted(q for q in pk if b in pk[q]))}")
print("== per package bucket sets")
for p in pk: print(p, len(pk[p]), "buckets:", "; ".join(f"{b[:28]}={len(v)}" for b, v in sorted(pk[p].items(), key=lambda kv: -len(kv[1]))))
# greedy: order buckets by packages, report after k fixes which pkgs have layer-1 clean
order = [b for b, _ in sorted(allb.items(), key=lambda kv: (-npk[kv[0]], -kv[1]))]
for k in (5, 10, 15, 20, len(order)):
    fixed = set(order[:k]); clean = [p for p in pk if set(pk[p]) <= fixed]
    rem = {p: len(set(pk[p]) - fixed) for p in pk}
    print(f"after top {k}: layer-1 clean: {clean}; remaining buckets per pkg: {rem}")
