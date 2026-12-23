from collections.abc import Callable
def ap(x: int, f: Callable[[int], int] | None = None) -> int:
    return f(x) if f is not None else x
