import pathlib, sys
out = pathlib.Path(sys.argv[1]); out.mkdir(exist_ok=True)
P = {}
P["union_int_str"] = '''
def f(x: int | str) -> str:
    if isinstance(x, int):
        return str(x + 1)
    return x.upper()
'''
P["optional_str"] = '''
def f(x: str | None = None) -> str | None:
    if x is None:
        return None
    return x.upper()
'''
P["optional_in_tuple"] = '''
def f(x: str) -> tuple[str | None, int]:
    return (x if x else None, len(x))
'''
P["optional_attr"] = '''
class C:
    def __init__(self, name: str | None) -> None:
        self.name = name
    def get(self) -> str:
        return self.name if self.name is not None else ""
'''
P["optional_list_attr"] = '''
class C:
    def __init__(self) -> None:
        self.items: list[str] | None = None
    def add(self, s: str) -> int:
        if self.items is None:
            self.items = []
        self.items.append(s)
        return len(self.items)
'''
P["final"] = '''
from typing import Final
MAX: Final = 10
NAME: Final[str] = "x"
def f() -> int:
    return MAX + len(NAME)
'''
P["literal"] = '''
from typing import Literal
def f(mode: Literal["r", "w"]) -> int:
    return 1 if mode == "r" else 2
'''
P["namedtuple"] = '''
from typing import NamedTuple
class Pt(NamedTuple):
    x: int
    y: int
def f(a: int) -> int:
    p = Pt(a, 2)
    x, y = p
    return p.x + y
'''
P["typeddict"] = '''
from typing import TypedDict
class Cfg(TypedDict):
    name: str
    n: int
def f(c: Cfg) -> int:
    return c["n"] + len(c["name"])
'''
P["overload"] = '''
from typing import overload
@overload
def f(x: int) -> int: ...
@overload
def f(x: str) -> str: ...
def f(x: int | str) -> int | str:
    return x
'''
P["protocol"] = '''
from typing import Protocol
class HasLen(Protocol):
    def size(self) -> int: ...
class A:
    def size(self) -> int:
        return 3
def f(x: HasLen) -> int:
    return x.size()
def g() -> int:
    return f(A())
'''
P["typevar_plain_fn"] = '''
from typing import TypeVar
T = TypeVar("T")
def first(xs: list[T]) -> T:
    return xs[0]
def g() -> int:
    return first([1, 2]) + len(first(["a"]))
'''
P["typevar_bound"] = '''
from typing import TypeVar
class B:
    def v(self) -> int:
        return 1
T = TypeVar("T", bound=B)
def ident(x: T) -> T:
    return x
def g() -> int:
    return ident(B()).v()
'''
P["pep695_generic_fn"] = '''
def first[T](xs: list[T]) -> T:
    return xs[0]
def g() -> int:
    return first([1, 2])
'''
P["generic_class"] = '''
from typing import Generic, TypeVar
T = TypeVar("T")
class Box(Generic[T]):
    def __init__(self, v: T) -> None:
        self.v = v
    def get(self) -> T:
        return self.v
def g() -> int:
    return Box(3).get() + len(Box("a").get())
'''
P["self_type"] = '''
from typing import Self
class B:
    def __init__(self) -> None:
        self.n = 0
    def inc(self) -> Self:
        self.n += 1
        return self
def g() -> int:
    return B().inc().inc().n
'''
P["callable_param"] = '''
from collections.abc import Callable
def ap(f: Callable[[int], int], x: int) -> int:
    return f(x)
def dbl(x: int) -> int:
    return 2 * x
def g() -> int:
    return ap(dbl, 3)
'''
P["callable_optional"] = '''
from collections.abc import Callable
def ap(x: int, f: Callable[[int], int] | None = None) -> int:
    return f(x) if f is not None else x
'''
P["callable_attr"] = '''
from collections.abc import Callable
class H:
    def __init__(self, f: Callable[[str], str]) -> None:
        self.f = f
    def run(self, s: str) -> str:
        return self.f(s)
'''
P["type_alias_assign"] = '''
Pos = int
Key = tuple[str, ...]
def f(p: Pos, k: Key) -> int:
    return p + len(k)
'''
P["type_alias_union"] = '''
from typing import Union
NumStr = Union[int, str]
def f(p: NumStr) -> str:
    return str(p)
'''
P["type_stmt"] = '''
type Pos = int
def f(p: Pos) -> int:
    return p + 1
'''
P["bytes_basic"] = '''
def f(b: bytes) -> int:
    return len(b) + b[0]
def g(s: str) -> bytes:
    return s.encode("utf-8") + b"x"
'''
P["bytearray"] = '''
def f(b: bytes) -> bytes:
    buf = bytearray()
    buf += b
    return bytes(buf)
'''
P["with_open"] = '''
def f(path: str) -> str:
    with open(path, encoding="utf-8") as fp:
        return fp.read()
'''
P["try_finally"] = '''
def f(xs: list[int]) -> int:
    try:
        return xs[0]
    except IndexError:
        return -1
    finally:
        xs.append(1)
'''
P["exc_custom_attrs"] = '''
class PErr(Exception):
    def __init__(self, path: str, lineno: int) -> None:
        super().__init__(path, lineno)
        self.path = path
        self.lineno = lineno
def f(x: int) -> int:
    try:
        if x < 0:
            raise PErr("p", x)
    except PErr as e:
        return e.lineno
    return x
'''
P["exc_custom_str"] = '''
class PErr(ValueError):
    def __str__(self) -> str:
        return "perr"
def f(x: int) -> int:
    if x < 0:
        raise PErr("neg")
    return x
'''
P["exc_plain_subclass"] = '''
class PErr(ValueError):
    """doc"""
class QErr(PErr):
    pass
def f(x: int) -> int:
    try:
        if x < 0:
            raise QErr("neg")
    except PErr as e:
        return len(str(e))
    return x
'''
P["raise_from"] = '''
def f(s: str) -> int:
    try:
        return int(s)
    except ValueError as e:
        raise TypeError("bad " + s) from e
'''
P["dataclass_frozen"] = '''
from dataclasses import dataclass
@dataclass(frozen=True)
class P:
    x: int
    y: str = "a"
def f() -> int:
    return P(1).x
'''
P["dataclass_slots_field"] = '''
from dataclasses import dataclass, field
@dataclass(slots=True)
class P:
    x: int
    ys: list[int] = field(default_factory=list)
def f() -> int:
    return P(1).x + len(P(2).ys)
'''
P["dataclass_optional_field"] = '''
from dataclasses import dataclass
@dataclass
class P:
    x: int
    name: str | None = None
def f() -> bool:
    return P(1).name is None
'''
P["property"] = '''
class C:
    def __init__(self) -> None:
        self._n = 1
    @property
    def n(self) -> int:
        return self._n
    @n.setter
    def n(self, v: int) -> None:
        self._n = v
def f() -> int:
    c = C()
    c.n = 4
    return c.n
'''
P["static_class_method"] = '''
class C:
    def __init__(self, n: int) -> None:
        self.n = n
    @classmethod
    def make(cls, n: int) -> "C":
        return cls(n)
    @staticmethod
    def two() -> int:
        return 2
def f() -> int:
    return C.make(1).n + C.two()
'''
P["user_decorator"] = '''
from collections.abc import Callable
def deco(f: Callable[[int], int]) -> Callable[[int], int]:
    def w(x: int) -> int:
        return f(x) + 1
    return w
@deco
def g(x: int) -> int:
    return x
'''
P["functools_wraps_paramspec"] = '''
import functools
from collections.abc import Callable
from typing import ParamSpec, TypeVar
P = ParamSpec("P")
R = TypeVar("R")
def deco(f: Callable[P, R]) -> Callable[P, R]:
    @functools.wraps(f)
    def w(*a: P.args, **k: P.kwargs) -> R:
        return f(*a, **k)
    return w
@deco
def g(x: int) -> int:
    return x
'''
P["lambda_sorted_key"] = '''
def f(xs: list[tuple[str, int]]) -> list[tuple[str, int]]:
    return sorted(xs, key=lambda t: t[1])
'''
P["lambda_value"] = '''
def f(x: int) -> int:
    g = lambda y: y + x
    return g(2)
'''
P["nested_def_closure"] = '''
def f(n: int) -> int:
    def inner(k: int) -> int:
        return k + n
    return inner(1)
'''
P["nested_def_in_if"] = '''
def f(n: int) -> int:
    if n > 0:
        def inner(k: int) -> int:
            return k + n
        return inner(1)
    return 0
'''
P["genexp_args"] = '''
def f(xs: list[str]) -> str:
    out: list[str] = []
    out.extend(x.upper() for x in xs)
    return ",".join(x for x in out) + str(sum(len(x) for x in xs)) + str(any(x for x in xs))
'''
P["genexp_tuple_frozenset"] = '''
A = frozenset(chr(i) for i in range(32)) | frozenset("x")
B = tuple(x * 2 for x in range(3))
def f(c: str) -> bool:
    return c in A and len(B) == 3
'''
P["star_args_kwargs"] = '''
def f(*args: int, **kw: str) -> int:
    return sum(args) + len(kw)
def g() -> int:
    return f(1, 2, a="b")
'''
P["kwonly_posonly"] = '''
def f(a: int, /, b: int = 1, *, c: int = 2) -> int:
    return a + b + c
def g() -> int:
    return f(1, c=3)
'''
P["re_module"] = '''
import re
_R = re.compile(r"(\\d+)-(\\d+)")
def f(s: str) -> int:
    m = _R.match(s)
    if m is None:
        return -1
    return int(m.group(1)) + int(m[2])
def g(m: re.Match[str]) -> str:
    return m.group(0)
def h(p: re.Pattern[str], s: str) -> list[str]:
    return p.findall(s)
'''
P["enum_basic"] = '''
import enum
class Color(enum.Enum):
    RED = 1
    BLUE = 2
def f(c: Color) -> int:
    return 1 if c is Color.RED else c.value
'''
P["abc_abstract"] = '''
import abc
class B(abc.ABC):
    @abc.abstractmethod
    def v(self) -> int: ...
class A(B):
    def v(self) -> int:
        return 1
def f(b: B) -> int:
    return b.v()
'''
P["slots"] = '''
class C:
    __slots__ = ("a", "b")
    def __init__(self, a: int, b: str) -> None:
        self.a = a
        self.b = b
def f() -> int:
    return C(1, "x").a
'''
P["abc_collections_params"] = '''
from collections.abc import Iterable, Iterator, Mapping, Sequence
def f(xs: Iterable[int], m: Mapping[str, int], s: Sequence[str]) -> int:
    t = 0
    for x in xs:
        t += x
    for k, v in m.items():
        t += v + len(k)
    return t + len(s) + len(s[0])
def g(n: int) -> Iterator[int]:
    for i in range(n):
        yield i
'''
P["str_methods"] = '''
def f(s: str) -> str:
    a, sep, b = s.partition("=")
    parts = s.split(",", 1)
    ok = s.startswith(("a", "b")) or s.endswith("z") or s.isdigit() or s.isspace()
    t = s.strip().lower().replace("a", "b").rjust(4, "0").ljust(5).zfill(6)
    u = "{}-{:>3}".format(a, b) + "%s=%d" % (sep, len(parts))
    v = s.removeprefix("x").casefold().title().expandtabs().center(9)
    w = "".join(reversed(s)) + s[::-1] + s.translate({97: "b"})
    return t + u + v + w + str(ok) + s.encode().decode() + str(s.find("a")) + str(s.count("a"))
'''
P["nested_containers"] = '''
def f() -> int:
    d: dict[str, list[tuple[int, str]]] = {}
    d.setdefault("a", []).append((1, "x"))
    e: dict[tuple[str, str], int] = {("a", "b"): 1}
    g: list[dict[str, int]] = [{"a": 1}]
    h: dict[int, set[str]] = {1: {"a"}}
    return len(d) + e[("a", "b")] + g[0]["a"] + len(h[1])
'''
P["container_of_optional"] = '''
def f() -> int:
    xs: list[str | None] = ["a", None]
    d: dict[str, int | None] = {"a": None}
    return len(xs) + len(d)
'''
P["container_of_union"] = '''
def f() -> int:
    xs: list[int | str] = [1, "a"]
    return len(xs)
'''
P["qualified_typing"] = '''
import typing as t
import collections.abc as cabc
def f(x: t.Optional[int], y: t.List[str], z: cabc.Sequence[int]) -> t.Tuple[int, ...]:
    return (len(y), len(z))
'''
P["typing_legacy_aliases"] = '''
from typing import Dict, List, Optional, Set, Tuple, Iterator, Sequence
def f(x: Optional[int], y: List[str], d: Dict[str, int], s: Set[int], t: Tuple[int, str]) -> int:
    return len(y) + len(d) + len(s) + t[0] + (x or 0)
'''
P["datetime_mod"] = '''
from datetime import date, datetime, timedelta
def f(d: date, n: int) -> date:
    return d + timedelta(days=n)
def g(a: datetime, b: datetime) -> float:
    return (a - b).total_seconds()
'''
P["pathlib_mod"] = '''
from pathlib import Path
def f(p: Path) -> str:
    return (p / "x").name
'''
P["import_in_function"] = '''
def f(x: float) -> float:
    import math
    return math.sqrt(x)
'''
P["future_annotations_strings"] = '''
from __future__ import annotations
class Node:
    def __init__(self, nxt: "Node | None") -> None:
        self.nxt: Node | None = nxt
    def depth(self) -> int:
        return 0 if self.nxt is None else 1 + self.nxt.depth()
'''
P["dunder_eq_hash_lt"] = '''
class V:
    def __init__(self, n: int) -> None:
        self.n = n
    def __eq__(self, o: object) -> bool:
        if not isinstance(o, V):
            return NotImplemented
        return self.n == o.n
    def __hash__(self) -> int:
        return hash(self.n)
    def __lt__(self, o: "V") -> bool:
        return self.n < o.n
    def __repr__(self) -> str:
        return f"V({self.n!r})"
def f() -> bool:
    return V(1) == V(1) and V(1) < V(2) and len({V(1), V(1)}) == 1
'''
P["dunder_container"] = '''
from collections.abc import Iterator
class Bag:
    def __init__(self) -> None:
        self.xs: list[int] = []
    def __len__(self) -> int:
        return len(self.xs)
    def __getitem__(self, i: int) -> int:
        return self.xs[i]
    def __iter__(self) -> Iterator[int]:
        return iter(self.xs)
    def __contains__(self, x: int) -> bool:
        return x in self.xs
    def __bool__(self) -> bool:
        return bool(self.xs)
def f(b: Bag) -> int:
    return len(b) + sum(x for x in b) + (1 if 3 in b else 0)
'''
P["classvar_annot"] = '''
from typing import ClassVar
class C:
    count: ClassVar[int] = 0
    names: ClassVar[tuple[str, ...]] = ("a", "b")
    x: int
    def __init__(self) -> None:
        self.x = len(self.names)
'''
P["walrus_match"] = '''
def f(xs: list[int]) -> int:
    if (n := len(xs)) > 2:
        return n
    match n:
        case 0:
            return -1
        case _:
            return 0
'''
P["star_unpack"] = '''
def f(xs: list[int]) -> int:
    a, *rest = xs
    ys = [*rest, a]
    d = {**{"a": 1}, "b": 2}
    return a + len(ys) + len(d)
'''
P["module_const_tuple_dict"] = '''
NAMES = ("a", "b", "c")
TABLE = {"a": (1, 2), "b": (3, 4)}
RANGES = ((0, 5), (7, 9))
def f(s: str) -> int:
    return TABLE[s][0] + len(NAMES) + RANGES[1][0]
'''
P["isinstance_object_dispatch"] = '''
def f(o: object) -> str:
    if isinstance(o, bool):
        return "b"
    if isinstance(o, (int, float)):
        return str(o)
    if isinstance(o, str):
        return o.upper()
    if isinstance(o, (list, tuple)):
        return ",".join(f(x) for x in o)
    if isinstance(o, dict):
        return str(len(o))
    raise TypeError(type(o).__name__)
'''
P["any_passthrough"] = '''
from typing import Any
def f(d: dict[str, Any], k: str) -> Any:
    v = d[k]
    if isinstance(v, str):
        return v.upper()
    return v
'''
P["assert_cast_typechecking"] = '''
from typing import TYPE_CHECKING, cast
if TYPE_CHECKING:
    from collections.abc import Sequence
def f(x: object, s: "Sequence[int]") -> int:
    assert isinstance(x, int), "no"
    return cast(int, x) + len(s)
'''
P["metaclass_kw"] = '''
import abc
class B(metaclass=abc.ABCMeta):
    @abc.abstractmethod
    def v(self) -> int: ...
'''
P["async_def"] = '''
async def f(x: int) -> int:
    return x + 1
'''
P["yield_from"] = '''
from collections.abc import Iterator
def a(n: int) -> Iterator[int]:
    yield from range(n)
def b(n: int) -> Iterator[tuple[int, str]]:
    for i in a(n):
        yield i, str(i)
'''
P["contextmanager"] = '''
import contextlib
from collections.abc import Iterator
@contextlib.contextmanager
def cm(x: int) -> Iterator[int]:
    yield x
def f() -> int:
    with cm(1) as v:
        return v
'''
P["user_context_manager"] = '''
from types import TracebackType
class CM:
    def __enter__(self) -> int:
        return 1
    def __exit__(self, t: type[BaseException] | None, v: BaseException | None, tb: TracebackType | None) -> None:
        return None
def f() -> int:
    with CM() as v:
        return v
'''
P["sys_version_check"] = '''
import sys
if sys.version_info >= (3, 11):
    X = 1
else:
    X = 2
def f() -> int:
    return X
'''
P["dict_methods"] = '''
def f(d: dict[str, int]) -> int:
    a = d.get("a", 0) + d.pop("b", 1)
    d.update({"c": 2})
    for k, v in sorted(d.items()):
        a += v
    return a + len(list(d.keys())) + len({**d}) + (d.get("zz") or 0)
'''
P["type_obj_values"] = '''
KINDS = (list, tuple)
def f(o: object, t: type[Exception]) -> bool:
    return isinstance(o, KINDS) or issubclass(t, ValueError)
'''
P["getattr_hasattr"] = '''
def f(o: object) -> str:
    if hasattr(o, "name"):
        return str(getattr(o, "name", ""))
    return type(o).__name__
'''
P["str_none_tuple_return"] = '''
def f(s: str) -> tuple[str, str] | None:
    if "=" not in s:
        return None
    a, _, b = s.partition("=")
    return a, b
'''
P["inherit_builtin"] = '''
class MyStr(str):
    def shout(self) -> str:
        return self.upper()
class MyDict(dict[str, int]):
    pass
'''
P["int_enum_flag"] = '''
import enum
class F(enum.IntFlag):
    A = 1
    B = 2
def f(x: F) -> bool:
    return bool(x & F.A)
'''
P["functools_misc"] = '''
import functools
import itertools
import operator
def f(xs: list[int]) -> int:
    return functools.reduce(operator.add, xs, 0) + len(list(itertools.chain(xs, xs)))
@functools.total_ordering
class V:
    def __init__(self, n: int) -> None:
        self.n = n
    def __eq__(self, o: object) -> bool:
        return isinstance(o, V) and self.n == o.n
    def __lt__(self, o: "V") -> bool:
        return self.n < o.n
'''
P["global_stmt_mutable_module"] = '''
_cache: dict[str, int] = {}
_count = 0
def f(s: str) -> int:
    global _count
    _count += 1
    if s not in _cache:
        _cache[s] = len(s)
    return _cache[s] + _count
'''
P["string_io_struct"] = '''
import io
import struct
def f(xs: list[int]) -> bytes:
    b = io.BytesIO()
    for x in xs:
        b.write(struct.pack("<I", x))
    return b.getvalue()
'''
P["int_float_ops"] = '''
import math
def f(x: float, n: int) -> float:
    return math.floor(x) + round(x, 2) + divmod(n, 3)[0] + abs(n) + pow(n, 2) + int(x) + float(n) + min(n, 3) + max(x, 1.0)
'''
for k, v in P.items():
    (out / f"p_{k}.py").write_text(v.lstrip("\n"))
print(len(P))
