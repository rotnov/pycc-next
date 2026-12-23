from typing import Any, cast

def size(x: object) -> int:
    if isinstance(x, (list, tuple, dict, str)):
        return len(x)
    return 1

def pick(d: dict[str, Any], k: str) -> str:
    v = d.get(k)
    return v if isinstance(v, str) else repr(v)

def main() -> None:
    things: list[object] = [1, "abc", [1, 2], {"a": 1}, 2.5, None]
    print([size(t) for t in things], [type(t).__name__ for t in things])
    cfg: dict[str, Any] = {"host": "h", "port": 80, "tags": ["x"]}
    port = cast(int, cfg["port"])
    print(pick(cfg, "host"), pick(cfg, "port"), port + 1, cfg["tags"][0])

main()
