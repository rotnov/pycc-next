def main() -> None:
    grid = [[r * c for c in range(4)] for r in range(3)]
    flat = [x for row in grid for x in row if x % 2 == 0]
    sq = {x: x * x for x in range(5)}
    inv = {v: k for k, v in sq.items()}
    tr = [list(col) for col in zip(*grid)]
    print(grid, flat, sq, inv[16], tr)
    print(any(x > 5 for x in flat), all(isinstance(x, int) for x in flat), sum(1 for _ in flat))
    words = ["b", "a", "c"]
    print(sorted(words, reverse=True), list(enumerate(words, 1)), [w * 2 for w in words][-1])

main()
