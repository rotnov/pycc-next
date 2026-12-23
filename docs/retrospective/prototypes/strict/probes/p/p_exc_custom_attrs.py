class PErr(Exception):
    def __init__(self, path: str, lineno: int) -> None:
        super().__init__(path, lineno)
        self.path = path
        self.lineno = lineno
def f(x: int) -> int:
    try:
        if x < 0:
            raise PErr("p", x)
    except PErr as e:
        return e.lineno
    return x
