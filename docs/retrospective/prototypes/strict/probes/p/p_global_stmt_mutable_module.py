_cache: dict[str, int] = {}
_count = 0
def f(s: str) -> int:
    global _count
    _count += 1
    if s not in _cache:
        _cache[s] = len(s)
    return _cache[s] + _count
