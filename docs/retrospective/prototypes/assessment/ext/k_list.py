def dot(a: list[float], b: list[float]) -> float:
    s = 0.0
    for i in range(len(a)):
        s += a[i] * b[i]
    return s

def prefix(xs: list[int]) -> list[int]:
    out: list[int] = []
    s = 0
    for x in xs:
        s += x
        out.append(s)
    return out
