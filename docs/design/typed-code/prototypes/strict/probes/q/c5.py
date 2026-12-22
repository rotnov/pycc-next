from collections.abc import Mapping
def f(m: Mapping[str, int]) -> int:
    t = 0
    for k, v in m.items():
        t += v
    return t
