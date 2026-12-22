def f(a: int, /, b: int = 1, *, c: int = 2) -> int:
    return a + b + c
def g() -> int:
    return f(1, c=3)
