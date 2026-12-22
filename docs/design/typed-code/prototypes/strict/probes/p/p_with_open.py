def f(path: str) -> str:
    with open(path, encoding="utf-8") as fp:
        return fp.read()
