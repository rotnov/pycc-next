from collections.abc import Callable
def f(x: int) -> int:
    g: Callable[[int], int] = lambda y: y + x
    return g(2)
