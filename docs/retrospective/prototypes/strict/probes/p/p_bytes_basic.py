def f(b: bytes) -> int:
    return len(b) + b[0]
def g(s: str) -> bytes:
    return s.encode("utf-8") + b"x"
