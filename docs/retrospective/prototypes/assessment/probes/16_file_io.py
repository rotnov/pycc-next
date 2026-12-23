import os
import tempfile
from pathlib import Path

def main() -> None:
    d = tempfile.mkdtemp()
    p = os.path.join(d, "a.txt")
    with open(p, "w", encoding="utf-8") as f:
        f.write("one\ntwo\nthree\n")
    with open(p) as f:
        lines = [ln.rstrip("\n") for ln in f]
    print(lines, os.path.exists(p), os.path.basename(p))
    q = Path(d) / "b.txt"
    q.write_text("hello")
    print(q.read_text(), q.suffix, q.name, sorted(x.name for x in Path(d).iterdir()))

main()
