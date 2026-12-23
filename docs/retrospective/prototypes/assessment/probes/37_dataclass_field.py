from dataclasses import dataclass, field, asdict, replace

@dataclass(frozen=True, order=True)
class Version:
    major: int
    minor: int = 0
    tags: tuple[str, ...] = ()

@dataclass(slots=True)
class Cart:
    owner: str
    items: list[str] = field(default_factory=list)
    prices: dict[str, float] = field(default_factory=dict)
    total: float = field(init=False, default=0.0)

    def add(self, name: str, price: float) -> None:
        self.items.append(name)
        self.prices[name] = price
        self.total += price

def main() -> None:
    a, b = Version(1, 2), Version(1, 10, ("rc",))
    print(a < b, max(a, b), replace(a, minor=5), hash(a) == hash(Version(1, 2)), asdict(b))
    c = Cart("z")
    c.add("pen", 1.5); c.add("ink", 3.0)
    print(c, c.total)
    try:
        a.major = 3  # type: ignore[misc]
    except Exception as e:
        print(type(e).__name__)

main()
