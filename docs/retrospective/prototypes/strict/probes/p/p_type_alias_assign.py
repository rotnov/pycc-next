Pos = int
Key = tuple[str, ...]
def f(p: Pos, k: Key) -> int:
    return p + len(k)
