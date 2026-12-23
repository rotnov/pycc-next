from typing import Optional
class N:
    def __init__(self, v: int, nxt: Optional["N"]) -> None:
        self.v = v
        self.nxt = nxt
def f(n: int) -> int:
    a = N(n, None)
    b = N(1, a)
    return b.nxt.v if b.nxt is not None else 0
