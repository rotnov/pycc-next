from types import TracebackType
class CM:
    def __enter__(self) -> int:
        return 1
    def __exit__(self, t: type[BaseException] | None, v: BaseException | None, tb: TracebackType | None) -> None:
        return None
def f() -> int:
    with CM() as v:
        return v
