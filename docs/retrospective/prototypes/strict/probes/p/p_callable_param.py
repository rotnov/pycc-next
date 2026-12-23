from collections.abc import Callable
def ap(f: Callable[[int], int], x: int) -> int:
    return f(x)
def dbl(x: int) -> int:
    return 2 * x
def g() -> int:
    return ap(dbl, 3)
