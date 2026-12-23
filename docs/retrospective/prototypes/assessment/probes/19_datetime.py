from datetime import date, datetime, timedelta

def main() -> None:
    d = date(2024, 2, 28) + timedelta(days=2)
    print(d.isoformat(), d.weekday(), (d - date(2024, 1, 1)).days)
    t = datetime(2024, 5, 17, 13, 45, 0)
    print(t.strftime("%Y/%m/%d %H:%M"), t.year, (t + timedelta(hours=12)).day)

main()
