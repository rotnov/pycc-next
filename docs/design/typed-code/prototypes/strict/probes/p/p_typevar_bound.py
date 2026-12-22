from typing import TypeVar
class B:
    def v(self) -> int:
        return 1
T = TypeVar("T", bound=B)
def ident(x: T) -> T:
    return x
def g() -> int:
    return ident(B()).v()
