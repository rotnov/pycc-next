from typing import ClassVar
class C:
    count: ClassVar[int] = 0
    names: ClassVar[tuple[str, ...]] = ("a", "b")
    x: int
    def __init__(self) -> None:
        self.x = len(self.names)
