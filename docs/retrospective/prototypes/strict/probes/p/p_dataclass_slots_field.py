from dataclasses import dataclass, field
@dataclass(slots=True)
class P:
    x: int
    ys: list[int] = field(default_factory=list)
def f() -> int:
    return P(1).x + len(P(2).ys)
