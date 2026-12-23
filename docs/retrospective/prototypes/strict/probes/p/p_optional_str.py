def f(x: str | None = None) -> str | None:
    if x is None:
        return None
    return x.upper()
