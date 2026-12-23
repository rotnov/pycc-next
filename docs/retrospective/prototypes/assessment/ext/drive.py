import sys, time, importlib
sys.path.insert(0, sys.argv[1]); mod=sys.argv[2]
m=importlib.import_module(mod)
def best(f, n=5):
    b=1e9
    for _ in range(n):
        t=time.perf_counter(); r=f(); b=min(b,time.perf_counter()-t)
    return b, r
text=("the quick brown fox jumps over the lazy dog " * 20000)
if mod=="k_scalar":
    print("longest(200000)  %.4f %s" % best(lambda: m.longest(200000)))
    print("count_vowels     %.4f %s" % best(lambda: m.count_vowels(text)))
    print("mean_sq(5e6)     %.4f %s" % best(lambda: m.mean_sq(5_000_000, 0.5)))
    print("collatz_len x1e6 calls %.4f %s" % best(lambda: sum(m.collatz_len(7) for _ in range(1_000_000))))
if mod=="k_class":
    print("count_words      %.4f %s" % best(lambda: m.count_words(text)))
if mod=="k_list":
    a=[float(i) for i in range(1_000_000)]; xs=list(range(1_000_000))
    print("dot 1e6          %.4f %s" % best(lambda: m.dot(a,a)))
    print("prefix 1e6       %.4f %s" % best(lambda: len(m.prefix(xs))))
if mod=="k_dict":
    print("wc               %.4f %s" % best(lambda: len(m.wc(text))))
    d=m.wc(text)
    print("top              %.4f %s" % best(lambda: m.top(d)))
