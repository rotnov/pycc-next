from typing import Literal
def f(mode: Literal["r", "w"]) -> int:
    return 1 if mode == "r" else 2
