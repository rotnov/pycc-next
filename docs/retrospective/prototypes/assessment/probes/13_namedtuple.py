from typing import NamedTuple

class Point(NamedTuple):
    x: int
    y: int
    label: str = ""

def main() -> None:
    p = Point(1, 2)
    q = p._replace(label="q")
    x, y, _ = q
    print(p, q, x + y, p[0], p < q, len(p))
    d = {p: "first"}
    print(d[Point(1, 2)])

main()
