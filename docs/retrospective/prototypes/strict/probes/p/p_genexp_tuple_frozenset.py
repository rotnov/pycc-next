A = frozenset(chr(i) for i in range(32)) | frozenset("x")
B = tuple(x * 2 for x in range(3))
def f(c: str) -> bool:
    return c in A and len(B) == 3
