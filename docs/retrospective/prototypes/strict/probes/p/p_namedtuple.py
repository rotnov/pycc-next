from typing import NamedTuple
class Pt(NamedTuple):
    x: int
    y: int
def f(a: int) -> int:
    p = Pt(a, 2)
    x, y = p
    return p.x + y
