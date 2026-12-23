import sys, time, importlib
sys.path.insert(0, sys.argv[1]); m=importlib.import_module("k2")
def best(f, n=3):
    b=1e9
    for _ in range(n):
        t=time.perf_counter(); r=f(); b=min(b,time.perf_counter()-t)
    return b, r
text=("The quick brown fox, jumps over the lazy dog! " * 5000)
a="ACGTTGCA"*150; b="TGCATGCC"*150
for name,f in [("fib(30)",lambda: m.fib(30)),("sieve(2e6)",lambda: m.sieve(2_000_000)),("tokenize",lambda: m.tokenize_count(text)),("simulate",lambda: m.simulate(1000,300)),("matmul_trace(250)",lambda: m.matmul_trace(250)),("lcs 1200x1200",lambda: m.lcs(a,b)),("sort_sum(3e5)",lambda: m.sort_sum(300000))]:
    t,r=best(f); print(f"{name:20s} {t:.4f} {r}")
