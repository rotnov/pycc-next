def f(o: object) -> int:
    n = 0
    if isinstance(o, list):
        for x in o:
            n += 1
    if isinstance(o, dict):
        for k, v in o.items():
            n += 1
    return n
