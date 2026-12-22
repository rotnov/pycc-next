def f(x: int | str) -> str:
    if isinstance(x, int):
        return str(x + 1)
    return x.upper()
