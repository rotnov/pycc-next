import sys
from collections import Counter

def tokenize(text: str) -> list[str]:
    cur: list[str] = []
    out: list[str] = []
    for ch in text.lower():
        if ch.isalnum():
            cur.append(ch)
        elif cur:
            out.append("".join(cur))
            cur = []
    if cur:
        out.append("".join(cur))
    return out

def main() -> int:
    text = "The quick brown fox. The lazy dog! the end?" * 3
    freq = Counter(tokenize(text))
    for w, n in freq.most_common(3):
        print(f"{w:<8}{n:>4}")
    print(len(freq), file=sys.stdout)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
