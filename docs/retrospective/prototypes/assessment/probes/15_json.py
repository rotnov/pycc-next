import json
from typing import Any

def load(s: str) -> dict[str, Any]:
    d = json.loads(s)
    assert isinstance(d, dict)
    return d

def main() -> None:
    d = load('{"name": "x", "tags": ["a", "b"], "n": 3, "nested": {"k": 1.5}}')
    name = d["name"]
    assert isinstance(name, str)
    tags = d["tags"]
    assert isinstance(tags, list)
    print(name.upper(), len(tags), d["n"] + 1, d["nested"]["k"])
    out: dict[str, object] = {"ok": True, "items": [1, 2, 3], "who": name}
    print(json.dumps(out, sort_keys=True))

main()
