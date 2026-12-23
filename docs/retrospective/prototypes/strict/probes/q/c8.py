import datetime
def f(y: int) -> str:
    d = datetime.date(y, 1, 1)
    return d.isoformat()
