import subprocess,sys,time,statistics
exes=sys.argv[2:]; n=int(sys.argv[1]); r={e:[] for e in exes}
for i in range(n):
    for e in exes[i%len(exes):]+exes[:i%len(exes)]:
        t=time.perf_counter(); subprocess.run(['./'+e],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); r[e].append(time.perf_counter()-t)
for e in exes: print(f"{e:22s} median {statistics.median(r[e])*1000:7.1f} ms  min {min(r[e])*1000:7.1f}")
