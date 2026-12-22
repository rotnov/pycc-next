from collections import deque


def bfs_counts(n: int) -> int:
    dist = [-1] * n
    dist[0] = 0
    queue: deque[int] = deque([0])
    while queue:
        u = queue.popleft()
        a = (2 * u) % n
        if dist[a] < 0:
            dist[a] = dist[u] + 1
            queue.append(a)
        b = (u + 1) % n
        if dist[b] < 0:
            dist[b] = dist[u] + 1
            queue.append(b)
    return dist[n - 1]


total = 0
for _ in range(10):
    total += bfs_counts(300_000)
print(total)
