def _g(xs: list[str]) -> list[str]:
    return [x.upper() for x in xs]
def f(s: str) -> str:
    return ",".join(_g(s.split(",")))
