from typing import Generic, TypeVar, Sequence

T = TypeVar("T")

class Stack(Generic[T]):
    def __init__(self) -> None:
        self.items: list[T] = []
    def push(self, x: T) -> None:
        self.items.append(x)
    def pop(self) -> T:
        return self.items.pop()
    def __len__(self) -> int:
        return len(self.items)

def first(xs: Sequence[T]) -> T:
    return xs[0]

def pairs[K, V](d: dict[K, V]) -> list[tuple[K, V]]:
    return list(d.items())

def main() -> None:
    s: Stack[int] = Stack()
    s.push(1); s.push(2)
    t: Stack[str] = Stack()
    t.push("a")
    print(s.pop() + 1, t.pop() + "!", len(s), first([3, 4]), first("xy"), first((1.5, 2.5)))
    print(pairs({"a": 1}))

main()
