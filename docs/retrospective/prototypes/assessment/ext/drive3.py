import sys, time, importlib
sys.path.insert(0, sys.argv[1]); m=importlib.import_module("k2")
def best(f, n=7):
    b=1e9
    for _ in range(n):
        t=time.perf_counter(); r=f(); b=min(b,time.perf_counter()-t)
    return b, r
text=("The quick brown fox, jumps over the lazy dog! " * 5000)
for name,f in [("fib(32)",lambda: m.fib(32)),("tokenize",lambda: m.tokenize_count(text)),("simulate(1000,3000)",lambda: m.simulate(1000,3000)),("sort_sum(3e5)",lambda: m.sort_sum(300000))]:
    t,r=best(f); print(f"{name:20s} {t:.4f} {r}")
