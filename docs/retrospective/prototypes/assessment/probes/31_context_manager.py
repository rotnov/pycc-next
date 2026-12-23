from contextlib import contextmanager
from typing import Iterator

class Timer:
    def __init__(self, name: str) -> None:
        self.name = name
    def __enter__(self) -> "Timer":
        print("enter", self.name)
        return self
    def __exit__(self, et: object, ev: object, tb: object) -> None:
        print("exit", self.name)

@contextmanager
def tag(name: str) -> Iterator[None]:
    print(f"<{name}>")
    yield
    print(f"</{name}>")

def main() -> None:
    with Timer("t") as t:
        print("body", t.name)
    with tag("b"):
        print("inner")
    try:
        with Timer("x"):
            raise ValueError("boom")
    except ValueError as e:
        print("caught", e)

main()
