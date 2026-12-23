class C:
    def __init__(self) -> None:
        self._n = 1
    @property
    def n(self) -> int:
        return self._n
    @n.setter
    def n(self, v: int) -> None:
        self._n = v
def f() -> int:
    c = C()
    c.n = 4
    return c.n
