from datetime import date, datetime, timedelta
def f(d: date, n: int) -> date:
    return d + timedelta(days=n)
def g(a: datetime, b: datetime) -> float:
    return (a - b).total_seconds()
