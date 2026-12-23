def f(xs: list[int]) -> int:
    a, *rest = xs
    ys = [*rest, a]
    d = {**{"a": 1}, "b": 2}
    return a + len(ys) + len(d)
