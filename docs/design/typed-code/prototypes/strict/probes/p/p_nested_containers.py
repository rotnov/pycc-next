def f() -> int:
    d: dict[str, list[tuple[int, str]]] = {}
    d.setdefault("a", []).append((1, "x"))
    e: dict[tuple[str, str], int] = {("a", "b"): 1}
    g: list[dict[str, int]] = [{"a": 1}]
    h: dict[int, set[str]] = {1: {"a"}}
    return len(d) + e[("a", "b")] + g[0]["a"] + len(h[1])
