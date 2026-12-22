class C:
    def __init__(self, name: str | None) -> None:
        self.name = name
    def get(self) -> str:
        return self.name if self.name is not None else ""
