class V:
    def __init__(self, n: int) -> None:
        self.n = n
    def __eq__(self, o: object) -> bool:
        if not isinstance(o, V):
            return NotImplemented
        return self.n == o.n
    def __hash__(self) -> int:
        return hash(self.n)
    def __lt__(self, o: "V") -> bool:
        return self.n < o.n
    def __repr__(self) -> str:
        return f"V({self.n!r})"
def f() -> bool:
    return V(1) == V(1) and V(1) < V(2) and len({V(1), V(1)}) == 1
