from collections.abc import Iterator
class Bag:
    def __init__(self) -> None:
        self.xs: list[int] = []
    def __len__(self) -> int:
        return len(self.xs)
    def __getitem__(self, i: int) -> int:
        return self.xs[i]
    def __iter__(self) -> Iterator[int]:
        return iter(self.xs)
    def __contains__(self, x: int) -> bool:
        return x in self.xs
    def __bool__(self) -> bool:
        return bool(self.xs)
def f(b: Bag) -> int:
    return len(b) + sum(x for x in b) + (1 if 3 in b else 0)
