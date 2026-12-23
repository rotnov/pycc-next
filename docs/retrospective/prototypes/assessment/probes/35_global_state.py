REGISTRY: dict[str, int] = {}
_counter = 0
DEBUG = False

def register(name: str) -> int:
    global _counter
    _counter += 1
    REGISTRY[name] = _counter
    return _counter

def main() -> None:
    register("a"); register("b")
    print(REGISTRY, _counter, DEBUG)

if __name__ == "__main__":
    main()
