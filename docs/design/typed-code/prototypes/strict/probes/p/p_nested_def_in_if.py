def f(n: int) -> int:
    if n > 0:
        def inner(k: int) -> int:
            return k + n
        return inner(1)
    return 0
