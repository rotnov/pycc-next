from typing import ClassVar

class Account:
    __slots__ = ("owner", "balance")
    rate: ClassVar[float] = 0.05
    owner: str
    balance: float

    def __init__(self, owner: str, balance: float = 0.0) -> None:
        self.owner = owner
        self.balance = balance

    def deposit(self, amt: float) -> "Account":
        if amt <= 0:
            raise ValueError("amount must be positive")
        self.balance += amt
        return self

    def accrue(self) -> None:
        self.balance *= 1 + Account.rate

def main() -> None:
    a = Account("o").deposit(100.0).deposit(50.0)
    a.accrue()
    print(a.owner, round(a.balance, 2), Account.rate)
    try:
        a.deposit(-1.0)
    except ValueError as e:
        print(e)

main()
