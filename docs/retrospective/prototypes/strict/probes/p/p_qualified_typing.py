import typing as t
import collections.abc as cabc
def f(x: t.Optional[int], y: t.List[str], z: cabc.Sequence[int]) -> t.Tuple[int, ...]:
    return (len(y), len(z))
