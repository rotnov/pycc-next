from collections.abc import Callable
def deco(f: Callable[[int], int]) -> Callable[[int], int]:
    def w(x: int) -> int:
        return f(x) + 1
    return w
@deco
def g(x: int) -> int:
    return x
