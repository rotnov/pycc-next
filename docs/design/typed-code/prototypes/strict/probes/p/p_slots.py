class C:
    __slots__ = ("a", "b")
    def __init__(self, a: int, b: str) -> None:
        self.a = a
        self.b = b
def f() -> int:
    return C(1, "x").a
