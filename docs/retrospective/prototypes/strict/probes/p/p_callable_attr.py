from collections.abc import Callable
class H:
    def __init__(self, f: Callable[[str], str]) -> None:
        self.f = f
    def run(self, s: str) -> str:
        return self.f(s)
