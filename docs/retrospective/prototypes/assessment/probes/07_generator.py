from typing import Iterator, Iterable

def fibs(limit: int) -> Iterator[int]:
    a, b = 0, 1
    while a < limit:
        yield a
        a, b = b, a + b

def chunks(xs: list[int], n: int) -> Iterator[list[int]]:
    for i in range(0, len(xs), n):
        yield xs[i:i + n]

def total(it: Iterable[int]) -> int:
    s = 0
    for x in it:
        s += x
    return s

def main() -> None:
    print(list(fibs(100)), total(fibs(1000)), total([1, 2, 3]), total(range(10)))
    print(list(chunks(list(range(7)), 3)))
    g = (x * x for x in range(5) if x % 2 == 0)
    print(next(g), list(g))

main()
