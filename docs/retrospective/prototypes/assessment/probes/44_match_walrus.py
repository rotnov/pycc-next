from dataclasses import dataclass

@dataclass
class Add:
    l: "Expr"
    r: "Expr"

@dataclass
class Num:
    v: int

@dataclass
class Neg:
    e: "Expr"

Expr = Add | Num | Neg

def ev(e: Expr) -> int:
    match e:
        case Num(v):
            return v
        case Add(l, r):
            return ev(l) + ev(r)
        case Neg(x):
            return -ev(x)

def cmd(parts: list[str]) -> str:
    match parts:
        case ["go", d]:
            return "going " + d
        case ["take", *items] if items:
            return "taking " + ",".join(items)
        case []:
            return "empty"
        case _:
            return "?"

def main() -> None:
    print(ev(Add(Num(2), Neg(Add(Num(3), Num(4))))))
    print(cmd(["go", "n"]), cmd(["take", "a", "b"]), cmd([]), cmd(["x"]))
    data = [1, 5, 9]
    if (n := len(data)) > 2:
        print(n)
    while (x := data.pop()) > 1:
        print(x)

main()
