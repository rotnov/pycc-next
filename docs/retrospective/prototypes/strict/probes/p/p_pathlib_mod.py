from pathlib import Path
def f(p: Path) -> str:
    return (p / "x").name
