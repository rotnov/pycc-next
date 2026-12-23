def main() -> None:
    a = {"x", "y", "z"}
    b = set(["y", "w"])
    print(sorted(a & b), sorted(a | b), sorted(a - b), sorted(a ^ b), "x" in a, a.issubset(b))
    a.add("q"); a.discard("x")
    fs = frozenset([1, 2, 3])
    seen: set[tuple[int, int]] = set()
    for p in [(1, 2), (1, 2), (2, 1)]:
        seen.add(p)
    print(len(a), len(seen), 2 in fs, sorted({len(w) for w in ["aa", "b", "cc"]}))
    index: dict[frozenset[int], str] = {fs: "k"}
    print(index[frozenset([3, 2, 1])])

main()
