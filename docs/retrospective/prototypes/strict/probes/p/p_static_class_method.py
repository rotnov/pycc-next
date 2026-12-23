class C:
    def __init__(self, n: int) -> None:
        self.n = n
    @classmethod
    def make(cls, n: int) -> "C":
        return cls(n)
    @staticmethod
    def two() -> int:
        return 2
def f() -> int:
    return C.make(1).n + C.two()
