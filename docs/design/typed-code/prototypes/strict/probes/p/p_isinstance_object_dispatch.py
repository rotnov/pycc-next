def f(o: object) -> str:
    if isinstance(o, bool):
        return "b"
    if isinstance(o, (int, float)):
        return str(o)
    if isinstance(o, str):
        return o.upper()
    if isinstance(o, (list, tuple)):
        return ",".join(f(x) for x in o)
    if isinstance(o, dict):
        return str(len(o))
    raise TypeError(type(o).__name__)
