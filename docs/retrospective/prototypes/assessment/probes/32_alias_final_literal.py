from typing import Final, Literal, TypeAlias
import typing as t

Vec: TypeAlias = list[float]
Matrix = list[Vec]
type Pair = tuple[int, int]
MAX: Final = 10
NAME: Final[str] = "n"
Mode = Literal["r", "w"]

def scale(v: Vec, k: float) -> Vec:
    return [x * k for x in v]

def open_mode(m: Mode) -> int:
    return 0 if m == "r" else 1

def swap(p: Pair) -> Pair:
    return (p[1], p[0])

def ident(m: Matrix) -> t.List[t.Optional[float]]:
    return [row[0] if row else None for row in m]

def main() -> None:
    print(scale([1.0, 2.0], 2.0), open_mode("w"), swap((1, 2)), MAX, NAME, ident([[1.0], []]))

main()
