def minmax(xs: list[int]) -> tuple[int, int]:
    return min(xs), max(xs)

def main() -> None:
    lo, hi = minmax([3, 1, 4, 1, 5])
    names = ["a", "b", "c"]
    ages = [30, 20, 10]
    pairs = list(zip(names, ages))
    for i, (n, a) in enumerate(pairs):
        print(i, n, a)
    first, *rest = names
    (a, b), c = (1, 2), 3
    print(lo, hi, first, rest, a + b + c, sorted(pairs, key=lambda p: p[1])[0])
    d = dict(zip(names, ages))
    print(d, tuple(reversed(names)), divmod(17, 5))
    recs: list[tuple[str, int, float]] = [("x", 1, 1.5), ("y", 2, 2.5)]
    print(sum(r[1] * r[2] for r in recs))

main()
