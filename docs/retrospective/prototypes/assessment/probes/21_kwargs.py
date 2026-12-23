def fmt(*parts: str, sep: str = "-", upper: bool = False) -> str:
    s = sep.join(parts)
    return s.upper() if upper else s

def opts(name: str, **kw: int) -> str:
    return name + ":" + ",".join(f"{k}={v}" for k, v in sorted(kw.items()))

def clamp(x: int, lo: int = 0, hi: int = 10) -> int:
    return max(lo, min(hi, x))

def main() -> None:
    print(fmt("a", "b", "c"), fmt("a", "b", sep="+", upper=True), opts("o", b=2, a=1))
    print(clamp(15), clamp(-3, hi=5), clamp(x=7, lo=8))
    args = ["x", "y"]
    kw = {"a": 5}
    print(fmt(*args), opts("p", **kw))

main()
