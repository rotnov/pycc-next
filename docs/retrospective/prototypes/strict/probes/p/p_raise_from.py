def f(s: str) -> int:
    try:
        return int(s)
    except ValueError as e:
        raise TypeError("bad " + s) from e
