from typing import Dict, List, Optional, Set, Tuple, Iterator, Sequence
def f(x: Optional[int], y: List[str], d: Dict[str, int], s: Set[int], t: Tuple[int, str]) -> int:
    return len(y) + len(d) + len(s) + t[0] + (x or 0)
