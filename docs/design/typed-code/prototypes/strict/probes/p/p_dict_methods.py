def f(d: dict[str, int]) -> int:
    a = d.get("a", 0) + d.pop("b", 1)
    d.update({"c": 2})
    for k, v in sorted(d.items()):
        a += v
    return a + len(list(d.keys())) + len({**d}) + (d.get("zz") or 0)
