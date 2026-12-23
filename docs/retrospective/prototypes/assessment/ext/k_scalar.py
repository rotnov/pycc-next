def collatz_len(n: int) -> int:
    steps = 0
    while n != 1:
        if n % 2 == 0:
            n //= 2
        else:
            n = 3 * n + 1
        steps += 1
    return steps

def longest(limit: int) -> int:
    best = 0
    for i in range(1, limit):
        c = collatz_len(i)
        if c > best:
            best = c
    return best

def count_vowels(s: str) -> int:
    n = 0
    for ch in s:
        if ch in "aeiou":
            n += 1
    return n

def mean_sq(n: int, scale: float) -> float:
    acc = 0.0
    for i in range(n):
        x = i * scale
        acc += x * x
    return acc / n
