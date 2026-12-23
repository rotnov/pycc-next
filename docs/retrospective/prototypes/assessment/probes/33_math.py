import math

def stats(xs: list[float]) -> tuple[float, float]:
    m = sum(xs) / len(xs)
    var = sum((x - m) ** 2 for x in xs) / len(xs)
    return m, math.sqrt(var)

def main() -> None:
    m, sd = stats([2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0])
    print(m, sd, math.pi, math.floor(-2.5), math.ceil(2.1), math.isclose(0.1 + 0.2, 0.3))
    print(math.sin(1.0), math.log(10.0), math.exp(1.0), math.hypot(3.0, 4.0), math.inf, -math.inf, float("nan") != float("nan"))
    print(7 / 2, 7 // 2, 2 ** -1, 10 % 3.5, abs(-2.5), int(3.99), float(3), 1 / 3)
    try:
        print(1 / 0)
    except ZeroDivisionError as e:
        print(e)

main()
