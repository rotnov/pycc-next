def caesar(s: str, k: int) -> str:
    out: list[str] = []
    for ch in s:
        if ch.isalpha() and ch.isascii():
            base = ord("a") if ch.islower() else ord("A")
            out.append(chr((ord(ch) - base + k) % 26 + base))
        else:
            out.append(ch)
    return "".join(out)

def main() -> None:
    s = "Привет, wörld! 你好 🙂"
    print(len(s), s[0], s[-1], s.upper(), s[::-1], caesar("Hello, World", 3))
    print(sorted("bca"), "b" < "c", ord("你"), repr("a'b\n"), s.encode("utf-8")[:4], "ß".upper())

main()
