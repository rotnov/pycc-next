import subprocess, sys, time, statistics
def t(cmd, n=5):
    ts=[]
    for _ in range(n):
        s=time.perf_counter(); r=subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); ts.append(time.perf_counter()-s)
        if r.returncode!=0: return None
    return statistics.median(ts)
if __name__=="__main__":
    n=int(sys.argv[1]); print(f"{t(sys.argv[2:], n):.4f}")
