from typing import Callable

def make_counter(step: int) -> Callable[[], int]:
    n = 0
    def inc() -> int:
        nonlocal n
        n += step
        return n
    return inc

def apply(fs: list[Callable[[int], int]], x: int) -> int:
    for f in fs:
        x = f(x)
    return x

def compose(f: Callable[[int], int], g: Callable[[int], int]) -> Callable[[int], int]:
    return lambda x: f(g(x))

def main() -> None:
    c = make_counter(3)
    print(c(), c(), c())
    print(apply([lambda x: x + 1, lambda x: x * 10, abs], -5))
    h = compose(lambda x: x * 2, lambda x: x + 1)
    print(h(4), list(map(h, [1, 2, 3])), list(filter(lambda x: x > 1, [1, 2, 3])))
    table: dict[str, Callable[[int, int], int]] = {"add": lambda a, b: a + b, "mul": lambda a, b: a * b}
    print(table["add"](2, 3), table["mul"](2, 3))

main()
