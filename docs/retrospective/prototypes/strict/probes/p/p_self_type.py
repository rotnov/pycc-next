from typing import Self
class B:
    def __init__(self) -> None:
        self.n = 0
    def inc(self) -> Self:
        self.n += 1
        return self
def g() -> int:
    return B().inc().inc().n
