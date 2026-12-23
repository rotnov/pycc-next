import functools
import itertools
import operator
def f(xs: list[int]) -> int:
    return functools.reduce(operator.add, xs, 0) + len(list(itertools.chain(xs, xs)))
@functools.total_ordering
class V:
    def __init__(self, n: int) -> None:
        self.n = n
    def __eq__(self, o: object) -> bool:
        return isinstance(o, V) and self.n == o.n
    def __lt__(self, o: "V") -> bool:
        return self.n < o.n
