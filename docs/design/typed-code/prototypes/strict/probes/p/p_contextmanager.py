import contextlib
from collections.abc import Iterator
@contextlib.contextmanager
def cm(x: int) -> Iterator[int]:
    yield x
def f() -> int:
    with cm(1) as v:
        return v
