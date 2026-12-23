from typing import Protocol

class HasArea(Protocol):
    def area(self) -> float: ...

class Sq:
    def __init__(self, s: float) -> None:
        self.s = s
    def area(self) -> float:
        return self.s * self.s

class Circ:
    def __init__(self, r: float) -> None:
        self.r = r
    def area(self) -> float:
        return 3.0 * self.r * self.r

def total(shapes: list[HasArea]) -> float:
    return sum(s.area() for s in shapes)

def main() -> None:
    shapes: list[HasArea] = [Sq(2.0), Circ(1.0)]
    print(total(shapes))

main()
