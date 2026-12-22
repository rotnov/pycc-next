def f(b: bytes) -> bytes:
    buf = bytearray()
    buf += b
    return bytes(buf)
