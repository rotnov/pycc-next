def checksum(data: bytes) -> int:
    s = 0
    for b in data:
        s = (s * 31 + b) & 0xFFFFFFFF
    return s

def main() -> None:
    raw = "héllo wörld".encode("utf-8")
    print(len(raw), raw[:3], checksum(raw), raw.decode("utf-8").upper())
    buf = bytearray(b"abc")
    buf.append(100)
    buf[0] = 65
    print(bytes(buf), buf.hex(), b"a,b".split(b","), int.from_bytes(b"\x01\x00", "big"))

main()
