NAMES = ("a", "b", "c")
TABLE = {"a": (1, 2), "b": (3, 4)}
RANGES = ((0, 5), (7, 9))
def f(s: str) -> int:
    return TABLE[s][0] + len(NAMES) + RANGES[1][0]
