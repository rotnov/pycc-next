from typing import TypedDict
class Cfg(TypedDict):
    name: str
    n: int
def f(c: Cfg) -> int:
    return c["n"] + len(c["name"])
