import functools
from typing import Callable, ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")

def logged(f: Callable[P, R]) -> Callable[P, R]:
    @functools.wraps(f)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        print("call", f.__name__)
        return f(*args, **kwargs)
    return wrapper

@logged
def add(a: int, b: int) -> int:
    return a + b

def main() -> None:
    print(add(1, 2), add.__name__)

main()
