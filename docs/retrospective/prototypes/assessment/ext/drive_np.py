import sys, time, importlib
sys.path.insert(0, sys.argv[1]); m=importlib.import_module("k_np")
import numpy as np
def best(f, n=5):
    b=1e9
    for _ in range(n):
        t=time.perf_counter(); r=f(); b=min(b,time.perf_counter()-t)
    return b, r
N=int(sys.argv[2]) if len(sys.argv)>2 else 300
src=np.random.default_rng(0).random((N,N)); dst=np.zeros_like(src); a=np.random.default_rng(1).random(N*N)
print("relax      %.5f" % best(lambda: m.relax(src,dst))[0], float(dst.sum()))
print("clip_sum   %.5f %s" % best(lambda: m.clip_sum(a,0.2,0.8)))
print("normalize  %.5f" % best(lambda: m.normalize(a))[0])
t,_=best(lambda: dst.__setitem__((slice(1,-1),slice(1,-1)), 0.25*(src[:-2,1:-1]+src[2:,1:-1]+src[1:-1,:-2]+src[1:-1,2:])))
print("numpy-vectorized relax %.5f; np.clip.sum %.5f" % (t, best(lambda: np.clip(a,0.2,0.8).sum())[0]))
