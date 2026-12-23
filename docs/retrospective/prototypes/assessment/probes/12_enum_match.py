from enum import Enum, auto

class Color(Enum):
    RED = auto()
    GREEN = auto()
    BLUE = auto()

def warm(c: Color) -> bool:
    match c:
        case Color.RED:
            return True
        case Color.GREEN | Color.BLUE:
            return False

def classify(p: tuple[int, int]) -> str:
    match p:
        case (0, 0):
            return "origin"
        case (x, 0):
            return f"x-axis {x}"
        case (0, y):
            return f"y-axis {y}"
        case _:
            return "plane"

def main() -> None:
    for c in Color:
        print(c.name, c.value, warm(c))
    print(Color["RED"] is Color.RED, Color(2))
    print([classify(p) for p in [(0, 0), (3, 0), (0, 2), (1, 1)]])

main()
