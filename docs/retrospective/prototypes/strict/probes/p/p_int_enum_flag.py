import enum
class F(enum.IntFlag):
    A = 1
    B = 2
def f(x: F) -> bool:
    return bool(x & F.A)
