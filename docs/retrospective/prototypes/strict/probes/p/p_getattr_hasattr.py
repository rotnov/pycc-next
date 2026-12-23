def f(o: object) -> str:
    if hasattr(o, "name"):
        return str(getattr(o, "name", ""))
    return type(o).__name__
