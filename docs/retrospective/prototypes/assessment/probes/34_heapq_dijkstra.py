import heapq
import bisect

def dijkstra(adj: dict[int, list[tuple[int, int]]], src: int) -> dict[int, int]:
    dist: dict[int, int] = {src: 0}
    pq: list[tuple[int, int]] = [(0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, 1 << 60):
            continue
        for v, w in adj.get(u, []):
            nd = d + w
            if nd < dist.get(v, 1 << 60):
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    return dist

def main() -> None:
    adj = {0: [(1, 4), (2, 1)], 2: [(1, 2), (3, 5)], 1: [(3, 1)]}
    print(sorted(dijkstra(adj, 0).items()))
    xs = [1, 3, 5, 7]
    print(bisect.bisect_left(xs, 4), bisect.bisect_right(xs, 5), heapq.nlargest(2, xs))
    bisect.insort(xs, 4)
    print(xs)

main()
