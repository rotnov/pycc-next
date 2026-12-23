def main() -> None:
    s = "  Hello, World!  "
    t = s.strip()
    print(t.lower(), t.upper(), t.replace("l", "L"), t.find("World"), t.count("l"))
    parts = "a=1;b=22;c=333".split(";")
    kv = {p.split("=")[0]: int(p.split("=")[1]) for p in parts}
    print(kv)
    print("|".join(f"{k:>3}:{v:05d}" for k, v in kv.items()))
    print(f"{3.14159:.2f} {1234567:,} {255:x} {0.5:%} {'x':^7}|")
    print(t.startswith("Hello"), t.endswith("!"), t[::-1], t[1:5], t.title())
    print("abc".partition("b"), "a,b,,c".rsplit(",", 1), "x".zfill(4), "Ab".swapcase())
    print("%s has %d items (%.1f%%)" % ("cart", 3, 42.5))
    print("line1\nline2".splitlines(), "tab\there".expandtabs(4), "é".encode("utf-8"))

main()
