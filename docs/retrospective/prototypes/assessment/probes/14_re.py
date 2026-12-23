import re

WORD = re.compile(r"(\w+)@(\w+)\.com")

def emails(text: str) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for m in WORD.finditer(text):
        out.append((m.group(1), m.group(2)))
    return out

def main() -> None:
    print(emails("ann@corp.com, bob@site.com; nobody"))
    m = re.match(r"(\d+)-(\d+)", "10-20")
    if m is not None:
        print(int(m.group(1)) + int(m.group(2)))
    print(re.sub(r"\s+", " ", "a   b \t c"), re.split(r"[,;]", "a,b;c"), re.findall(r"\d", "a1b2"))

main()
