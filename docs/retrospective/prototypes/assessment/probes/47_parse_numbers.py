def safe_int(s: str, default: int = 0) -> int:
    try:
        return int(s)
    except ValueError:
        return default

def parse_floats(line: str) -> list[float]:
    out: list[float] = []
    for tok in line.split():
        try:
            out.append(float(tok))
        except ValueError as e:
            print("skip:", e)
    return out

def main() -> None:
    print(safe_int("12"), safe_int("x", -1), safe_int(" 7 "), parse_floats("1.5 x 2e3 nan"))
    print(int(2.9), int(-2.9), str(1.0), str(1e22), repr(0.1 + 0.2), float("inf"), 3 * "ab", bool(""), bool("0"))
    print(1 if [] else 2, None is None, not 0, 1 == 1.0, 1 < 2 < 3, "a" if 0 else "b")

main()
