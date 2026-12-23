class ParseError(Exception):
    def __init__(self, msg: str, line: int) -> None:
        super().__init__(msg)
        self.msg = msg
        self.line = line

    def __str__(self) -> str:
        return f"{self.msg} (line {self.line})"

def parse(lines: list[str]) -> list[int]:
    out: list[int] = []
    for i, ln in enumerate(lines, 1):
        if not ln.isdigit():
            raise ParseError(f"bad token {ln!r}", i)
        out.append(int(ln))
    return out

def main() -> None:
    try:
        parse(["1", "2", "x3"])
    except ParseError as e:
        print("error:", e, e.line)
    try:
        int("zz")
    except ValueError as e:
        print(type(e).__name__, e)
    print(parse(["4", "5"]))

main()
