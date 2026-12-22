from typing import Protocol
class HasLen(Protocol):
    def size(self) -> int: ...
class A:
    def size(self) -> int:
        return 3
def f(x: HasLen) -> int:
    return x.size()
def g() -> int:
    return f(A())
