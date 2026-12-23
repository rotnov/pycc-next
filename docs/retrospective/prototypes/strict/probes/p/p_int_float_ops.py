import math
def f(x: float, n: int) -> float:
    return math.floor(x) + round(x, 2) + divmod(n, 3)[0] + abs(n) + pow(n, 2) + int(x) + float(n) + min(n, 3) + max(x, 1.0)
