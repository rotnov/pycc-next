class E(Exception):
    pass
def f(n: int) -> int:
    if n < 0:
        raise E("neg")
    try:
        raise E("x")
    except E:
        return 1
