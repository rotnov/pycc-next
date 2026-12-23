def fib(n: int) -> int:
    return n if n < 2 else fib(n - 1) + fib(n - 2)

def sieve(limit: int) -> int:
    flags = [True] * (limit + 1)
    flags[0] = False
    flags[1] = False
    i = 2
    while i * i <= limit:
        if flags[i]:
            for j in range(i * i, limit + 1, i):
                flags[j] = False
        i += 1
    return sum(1 for f in flags if f)

def tokenize_count(text: str) -> int:
    words: dict[str, int] = {}
    cur: list[str] = []
    for ch in text:
        if ch.isalnum():
            cur.append(ch.lower())
        elif cur:
            w = "".join(cur)
            words[w] = words.get(w, 0) + 1
            cur = []
    best = 0
    for w, n in words.items():
        if n > best:
            best = n
    return best * 1000 + len(words)

class P:
    def __init__(self, x: float, v: float) -> None:
        self.x = x
        self.v = v

def simulate(n: int, steps: int) -> float:
    ps = [P(float(i), 0.0) for i in range(n)]
    for _ in range(steps):
        for p in ps:
            p.v += -0.01 * p.x
            p.x += 0.01 * p.v
    return sum(p.x for p in ps)

def matmul_trace(n: int) -> float:
    a = [[float(i * j % 7) for j in range(n)] for i in range(n)]
    b = [[float(i + j) for j in range(n)] for i in range(n)]
    tr = 0.0
    for i in range(n):
        ai = a[i]
        for k in range(n):
            tr += ai[k] * b[k][i]
    return tr

def lcs(a: str, b: str) -> int:
    prev = [0] * (len(b) + 1)
    for i in range(len(a)):
        cur = [0] * (len(b) + 1)
        for j in range(len(b)):
            if a[i] == b[j]:
                cur[j + 1] = prev[j] + 1
            else:
                cur[j + 1] = max(cur[j], prev[j + 1])
        prev = cur
    return prev[len(b)]

def sort_sum(n: int) -> int:
    xs = [(i * 7919) % 10007 for i in range(n)]
    xs.sort()
    pairs = [(x % 13, x) for x in xs]
    pairs.sort()
    return pairs[n // 2][1] + xs[n // 3]
