def f(xs: list[int]) -> int:
    if (n := len(xs)) > 2:
        return n
    match n:
        case 0:
            return -1
        case _:
            return 0
