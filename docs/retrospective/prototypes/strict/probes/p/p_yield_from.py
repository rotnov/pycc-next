from collections.abc import Iterator
def a(n: int) -> Iterator[int]:
    yield from range(n)
def b(n: int) -> Iterator[tuple[int, str]]:
    for i in a(n):
        yield i, str(i)
