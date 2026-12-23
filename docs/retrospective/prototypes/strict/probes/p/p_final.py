from typing import Final
MAX: Final = 10
NAME: Final[str] = "x"
def f() -> int:
    return MAX + len(NAME)
