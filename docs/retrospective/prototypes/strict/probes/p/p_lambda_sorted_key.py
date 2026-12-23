def f(xs: list[tuple[str, int]]) -> list[tuple[str, int]]:
    return sorted(xs, key=lambda t: t[1])
