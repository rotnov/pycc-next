from dataclasses import dataclass
@dataclass
class P:
    x: int
    name: str | None = None
def f() -> bool:
    return P(1).name is None
