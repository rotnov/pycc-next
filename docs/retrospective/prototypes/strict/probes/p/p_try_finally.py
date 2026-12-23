def f(xs: list[int]) -> int:
    try:
        return xs[0]
    except IndexError:
        return -1
    finally:
        xs.append(1)
