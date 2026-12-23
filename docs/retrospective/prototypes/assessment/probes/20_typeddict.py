from typing import TypedDict

class Movie(TypedDict):
    title: str
    year: int

def newest(ms: list[Movie]) -> Movie:
    best = ms[0]
    for m in ms:
        if m["year"] > best["year"]:
            best = m
    return best

def main() -> None:
    ms: list[Movie] = [{"title": "A", "year": 1990}, {"title": "B", "year": 2001}]
    print(newest(ms)["title"], newest(ms))

main()
