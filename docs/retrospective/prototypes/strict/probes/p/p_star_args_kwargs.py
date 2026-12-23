def f(*args: int, **kw: str) -> int:
    return sum(args) + len(kw)
def g() -> int:
    return f(1, 2, a="b")
