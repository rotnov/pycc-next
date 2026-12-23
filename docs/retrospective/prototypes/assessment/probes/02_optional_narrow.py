from typing import Optional

def find(xs: list[str], needle: str) -> Optional[int]:
    for i, x in enumerate(xs):
        if x == needle:
            return i
    return None

def describe(i: int | None) -> str:
    if i is None:
        return "missing"
    return f"at {i + 1}"

def main() -> None:
    xs = ["a", "b", "c"]
    print(describe(find(xs, "b")), describe(find(xs, "z")))
    cache: dict[str, Optional[int]] = {}
    for k in ["a", "q"]:
        cache[k] = find(xs, k)
    for k, v in cache.items():
        print(k, v if v is not None else -1)
    pair: tuple[int, str | None] = (1, None)
    print(pair)

main()
