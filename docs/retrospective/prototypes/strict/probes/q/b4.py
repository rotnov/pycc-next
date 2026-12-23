def f(x: str | None) -> int:
    return 0 if x is None else len(x)
