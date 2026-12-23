class PErr(ValueError):
    """doc"""
class QErr(PErr):
    pass
def f(x: int) -> int:
    try:
        if x < 0:
            raise QErr("neg")
    except PErr as e:
        return len(str(e))
    return x
