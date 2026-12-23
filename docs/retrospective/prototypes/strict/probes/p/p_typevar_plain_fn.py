from typing import TypeVar
T = TypeVar("T")
def first(xs: list[T]) -> T:
    return xs[0]
def g() -> int:
    return first([1, 2]) + len(first(["a"]))
