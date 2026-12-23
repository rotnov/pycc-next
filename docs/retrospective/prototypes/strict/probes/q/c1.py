import re
_R = re.compile(r"(\d+)-(\d+)")
def f(s: str) -> int:
    m = _R.match(s)
    if m is None:
        return -1
    return int(m.group(1)) + len(m.group(2))
