def show(v: int | str | list[int]) -> str:
    if isinstance(v, int):
        return f"int:{v * 2}"
    if isinstance(v, str):
        return "str:" + v.upper()
    return "list:" + str(sum(v))

def main() -> None:
    items: list[int | str] = [1, "two", 3]
    for it in items:
        print(show(it))
    print(show([1, 2, 3]))

main()
