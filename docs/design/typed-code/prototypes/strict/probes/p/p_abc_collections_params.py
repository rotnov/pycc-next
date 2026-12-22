from collections.abc import Iterable, Iterator, Mapping, Sequence
def f(xs: Iterable[int], m: Mapping[str, int], s: Sequence[str]) -> int:
    t = 0
    for x in xs:
        t += x
    for k, v in m.items():
        t += v + len(k)
    return t + len(s) + len(s[0])
def g(n: int) -> Iterator[int]:
    for i in range(n):
        yield i
