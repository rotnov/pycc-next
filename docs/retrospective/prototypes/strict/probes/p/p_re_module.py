import re
_R = re.compile(r"(\d+)-(\d+)")
def f(s: str) -> int:
    m = _R.match(s)
    if m is None:
        return -1
    return int(m.group(1)) + int(m[2])
def g(m: re.Match[str]) -> str:
    return m.group(0)
def h(p: re.Pattern[str], s: str) -> list[str]:
    return p.findall(s)
