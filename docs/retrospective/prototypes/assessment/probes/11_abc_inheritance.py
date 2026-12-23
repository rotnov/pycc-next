from abc import ABC, abstractmethod

class Shape(ABC):
    def __init__(self, name: str) -> None:
        self.name = name
    @abstractmethod
    def area(self) -> float: ...
    def describe(self) -> str:
        return f"{self.name}: {self.area():.2f}"

class Rect(Shape):
    def __init__(self, w: float, h: float) -> None:
        super().__init__("rect")
        self.w = w
        self.h = h
    def area(self) -> float:
        return self.w * self.h

class Square(Rect):
    def __init__(self, s: float) -> None:
        super().__init__(s, s)
        self.name = "square"

def main() -> None:
    shapes: list[Shape] = [Rect(2.0, 3.0), Square(4.0)]
    for s in shapes:
        print(s.describe(), isinstance(s, Square), type(s).__name__)

main()
