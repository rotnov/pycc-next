from typing import TYPE_CHECKING, cast
if TYPE_CHECKING:
    from collections.abc import Sequence
def f(x: object, s: "Sequence[int]") -> int:
    assert len(s) > 0, "no"
    return cast(int, x) + len(s)
