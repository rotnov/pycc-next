import csv
import io

def parse(text: str) -> list[dict[str, str]]:
    return list(csv.DictReader(io.StringIO(text)))

def main() -> None:
    rows = parse("name,qty\npen,3\nink,10\n")
    total = sum(int(r["qty"]) for r in rows)
    buf = io.StringIO()
    wr = csv.writer(buf)
    wr.writerow(["total", total])
    print(rows[0]["name"], total, buf.getvalue().strip())
    table = [("pen", 3), ("ink", 10)]
    print("\n".join("{:<5}|{:>4}".format(n, q) for n, q in table))

main()
