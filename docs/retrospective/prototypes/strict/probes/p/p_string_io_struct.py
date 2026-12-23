import io
import struct
def f(xs: list[int]) -> bytes:
    b = io.BytesIO()
    for x in xs:
        b.write(struct.pack("<I", x))
    return b.getvalue()
