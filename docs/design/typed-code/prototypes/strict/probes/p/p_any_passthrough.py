from typing import Any
def f(d: dict[str, Any], k: str) -> Any:
    v = d[k]
    if isinstance(v, str):
        return v.upper()
    return v
