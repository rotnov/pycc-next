class C:
    def __init__(self) -> None:
        self.items: list[str] | None = None
    def add(self, s: str) -> int:
        if self.items is None:
            self.items = []
        self.items.append(s)
        return len(self.items)
