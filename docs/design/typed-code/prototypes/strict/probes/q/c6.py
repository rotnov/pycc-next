def f(x: str | None, n: int) -> int:
    if x is None:
        return n
    return len(x) + n
