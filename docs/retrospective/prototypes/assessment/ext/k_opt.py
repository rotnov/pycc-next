def find(s: str, ch: str) -> int | None:
    for i, c in enumerate(s):
        if c == ch:
            return i
    return None

def pair(n: int) -> tuple[int, str]:
    return n, str(n)
