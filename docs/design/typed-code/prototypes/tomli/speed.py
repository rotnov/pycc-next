import gc, os, sys, time
sys.path.insert(0, sys.argv[1])
import tomli
with open(os.path.join(sys.argv[1], "benchmark", "data.toml"), "rb") as f:
    doc = f.read().decode()
tomli.loads(doc)
best = float("inf")
for _ in range(int(sys.argv[2])):
    gc.collect()
    t = time.perf_counter()
    for _ in range(100):
        tomli.loads(doc)
    best = min(best, time.perf_counter() - t)
print(f"{best*1000:.2f}", tomli._parser.__file__ if hasattr(tomli,'_parser') else '')
