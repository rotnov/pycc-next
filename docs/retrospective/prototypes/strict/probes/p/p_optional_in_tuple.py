def f(x: str) -> tuple[str | None, int]:
    return (x if x else None, len(x))
