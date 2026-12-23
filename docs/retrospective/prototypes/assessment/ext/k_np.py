import numpy as np
from numpy.typing import NDArray

def relax(src: NDArray[np.float64], dst: NDArray[np.float64]) -> None:
    n, m = src.shape
    for i in range(1, n - 1):
        for j in range(1, m - 1):
            dst[i, j] = 0.25 * (src[i - 1, j] + src[i + 1, j] + src[i, j - 1] + src[i, j + 1])

def clip_sum(a: NDArray[np.float64], lo: float, hi: float) -> float:
    s = 0.0
    for i in range(a.shape[0]):
        x = a[i]
        if x < lo:
            x = lo
        elif x > hi:
            x = hi
        s += x
    return s

def normalize(a: NDArray[np.float64]) -> NDArray[np.float64]:
    out = np.empty_like(a)
    mx = float(a.max())
    for i in range(a.shape[0]):
        out[i] = a[i] / mx
    return out

