import itertools
from functools import reduce, partial, lru_cache

@lru_cache(maxsize=None)
def ways(n: int) -> int:
    return 1 if n < 2 else ways(n - 1) + ways(n - 2)

def power(base: int, exp: int) -> int:
    return int(base ** exp)

def main() -> None:
    print(list(itertools.chain([1, 2], [3])), list(itertools.combinations("abc", 2)))
    print([(k, len(list(g))) for k, g in itertools.groupby("aabbbc")])
    print(reduce(lambda a, b: a * b, range(1, 6)), partial(power, 2)(10), ways(50))
    print(list(itertools.accumulate([1, 2, 3])), list(itertools.product([0, 1], repeat=2)))
    print(list(itertools.islice(itertools.count(5), 3)))

main()
