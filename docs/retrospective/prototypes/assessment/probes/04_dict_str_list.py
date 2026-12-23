def group(words: list[str]) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for w in words:
        out.setdefault(w[0], []).append(w)
    return out

def main() -> None:
    g = group(["apple", "avocado", "banana", "blueberry", "cherry"])
    for k, v in sorted(g.items()):
        print(k, len(v), ",".join(v))
    counts: dict[str, int] = {}
    for w in "the quick brown the lazy the end".split():
        counts[w] = counts.get(w, 0) + 1
    best = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    print(best[:2])
    nested: dict[str, dict[str, int]] = {"a": {"x": 1}}
    nested["a"]["y"] = 2
    print(nested, "a" in nested, nested.pop("a"))

main()
