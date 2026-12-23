def f(s: str) -> tuple[str, ...]:
    return tuple(s.split(","))
def g(t: tuple[int, int]) -> tuple[int, int]:
    return (t[1], t[0])
