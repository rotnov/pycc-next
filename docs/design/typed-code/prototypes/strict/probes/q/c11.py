def f(o: object) -> list[object]:
    return [o, o]
def g(o: list[object]) -> int:
    return len(o)
def h(d: dict[str, object]) -> object:
    return d["a"]
