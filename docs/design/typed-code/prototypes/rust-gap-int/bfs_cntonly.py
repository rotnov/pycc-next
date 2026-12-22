from collections import Counter


def bfs_counts(n: int) -> int:
    dist = [-1] * n
    counts: Counter[int] = Counter()
    for d in dist:
        counts[d] += 1
    return counts.most_common(1)[0][1] + len(counts)


total = 0
for _ in range(10):
    total += bfs_counts(300_000)
print(total)
