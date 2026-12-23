class PErr(ValueError):
    def __str__(self) -> str:
        return "perr"
def f(x: int) -> int:
    if x < 0:
        raise PErr("neg")
    return x
