import enum
class Color(enum.Enum):
    RED = 1
    BLUE = 2
def f(c: Color) -> int:
    return 1 if c is Color.RED else c.value
