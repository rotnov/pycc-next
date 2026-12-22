def f() -> int:
    xs: list[str | None] = ["a", None]
    d: dict[str, int | None] = {"a": None}
    return len(xs) + len(d)
