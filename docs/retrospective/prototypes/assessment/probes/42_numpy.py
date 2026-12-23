import numpy as np
from numpy.typing import NDArray

def smooth(a: NDArray[np.float64]) -> NDArray[np.float64]:
    out = np.zeros_like(a)
    for i in range(1, a.shape[0] - 1):
        out[i] = (a[i - 1] + a[i] + a[i + 1]) / 3.0
    return out

def main() -> None:
    a = np.arange(10, dtype=np.float64)
    s = smooth(a)
    print(float(s.sum()), float(np.dot(a, a)), a[2:5].tolist(), (a * 2.0).mean(), a.reshape(2, 5).shape)

main()
