def f(o: object) -> str:
    if isinstance(o, str):
        return o.upper()
    if isinstance(o, int):
        return str(o + 1)
    return ""
