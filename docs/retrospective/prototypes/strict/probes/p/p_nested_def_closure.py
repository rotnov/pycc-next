def f(n: int) -> int:
    def inner(k: int) -> int:
        return k + n
    return inner(1)
