import re
_R = re.compile(r"(\d+)")
def f(s: str) -> str:
    m = _R.match(s)
    if m is None:
        return ""
    a: str = m.group(1)
    return a.upper() + s[m.end():]
