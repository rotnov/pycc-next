def f(s: str) -> tuple[str, str] | None:
    if "=" not in s:
        return None
    a, _, b = s.partition("=")
    return a, b
