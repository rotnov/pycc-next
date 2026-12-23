from dataclasses import dataclass
@dataclass(frozen=True)
class P:
    x: int
    y: str = "a"
def f() -> int:
    return P(1).x
