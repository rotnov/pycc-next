def f() -> int:
    xs: list[int | str] = [1, "a"]
    return len(xs)
