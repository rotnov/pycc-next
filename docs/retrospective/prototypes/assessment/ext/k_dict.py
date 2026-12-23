def wc(text: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for w in text.split():
        counts[w] = counts.get(w, 0) + 1
    return counts

def top(counts: dict[str, int]) -> str:
    best = ""
    bn = -1
    for k, v in counts.items():
        if v > bn:
            best, bn = k, v
    return best
