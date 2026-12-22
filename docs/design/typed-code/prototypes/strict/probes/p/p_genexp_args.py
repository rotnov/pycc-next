def f(xs: list[str]) -> str:
    out: list[str] = []
    out.extend(x.upper() for x in xs)
    return ",".join(x for x in out) + str(sum(len(x) for x in xs)) + str(any(x for x in xs))
