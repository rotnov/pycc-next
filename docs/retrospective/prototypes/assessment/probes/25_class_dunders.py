from __future__ import annotations

class Vec:
    count = 0

    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y
        Vec.count += 1

    @property
    def norm2(self) -> float:
        return self.x * self.x + self.y * self.y

    @classmethod
    def zero(cls) -> Vec:
        return cls(0.0, 0.0)

    @staticmethod
    def dot(a: Vec, b: Vec) -> float:
        return a.x * b.x + a.y * b.y

    def __add__(self, o: Vec) -> Vec:
        return Vec(self.x + o.x, self.y + o.y)

    def __eq__(self, o: object) -> bool:
        return isinstance(o, Vec) and self.x == o.x and self.y == o.y

    def __hash__(self) -> int:
        return hash((self.x, self.y))

    def __lt__(self, o: Vec) -> bool:
        return self.norm2 < o.norm2

    def __repr__(self) -> str:
        return f"Vec({self.x}, {self.y})"

def main() -> None:
    a, b = Vec(1.0, 2.0), Vec(3.0, 4.0)
    print(a + b, a == Vec(1.0, 2.0), a != b, Vec.dot(a, b), Vec.zero(), sorted([b, a]), Vec.count)
    print({a: 1}[Vec(1.0, 2.0)], a.norm2, str(a), bool(a))

main()
