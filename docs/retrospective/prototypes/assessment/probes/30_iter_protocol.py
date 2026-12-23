from typing import Iterator

class Countdown:
    def __init__(self, n: int) -> None:
        self.n = n
    def __iter__(self) -> Iterator[int]:
        return self
    def __next__(self) -> int:
        if self.n <= 0:
            raise StopIteration
        self.n -= 1
        return self.n + 1

class Bag:
    def __init__(self) -> None:
        self.d: dict[str, int] = {}
    def add(self, k: str) -> None:
        self.d[k] = self.d.get(k, 0) + 1
    def __len__(self) -> int:
        return sum(self.d.values())
    def __getitem__(self, k: str) -> int:
        return self.d.get(k, 0)
    def __contains__(self, k: str) -> bool:
        return k in self.d
    def __iter__(self) -> Iterator[str]:
        return iter(sorted(self.d))

def main() -> None:
    print(list(Countdown(3)), sum(Countdown(4)))
    b = Bag()
    for w in "a b a c".split():
        b.add(w)
    print(len(b), b["a"], "z" in b, list(b), [k for k in b])

main()
