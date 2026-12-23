from dataclasses import dataclass

@dataclass
class Employee:
    name: str
    age: int
    salary: float

    def raise_by(self, pct: float) -> None:
        self.salary *= 1.0 + pct / 100.0

def main() -> None:
    staff = [Employee("ann", 31, 5000.0), Employee("bob", 25, 4200.5), Employee("cy", 44, 7100.0)]
    for e in staff:
        e.raise_by(10.0)
    staff.sort(key=lambda e: e.age)
    print([e.name for e in staff])
    print(sum(e.salary for e in staff))
    print(staff[0])
    oldest = max(staff, key=lambda e: e.age)
    print(oldest.name, oldest == staff[-1])

main()
