import subprocess, sys, re, collections
def load(path, inclusive):
    out = subprocess.run(["callgrind_annotate", "--threshold=100", "--auto=no", f"--inclusive={'yes' if inclusive else 'no'}", "--show=Ir,I1mr,Bcm,Bim,D1mr", path], capture_output=True, text=True).stdout
    d = collections.defaultdict(lambda: [0]*5)
    for line in out.splitlines():
        m = re.match(r"\s*" + r"(?:([\d,]+) \([^)]*\)|(\.|0))\s+"*5 + r"(.*)$", line)
        if not m: continue
        g=m.groups(); vals=[int(g[2*i].replace(',','')) if g[2*i] else 0 for i in range(5)]
        name = g[10]
        if 'PROGRAM TOTALS' in name: continue
        name = re.sub(r"^[^:]*:", "", name)   # drop file
        name = re.sub(r"'\d+", "", name)       # merge recursion levels (self cost only)
        for i,v in enumerate(vals): d[name][i]+=v
    return d
a = load(sys.argv[1], sys.argv[3]=="incl"); b = load(sys.argv[2], sys.argv[3]=="incl")
K = int(sys.argv[4]) if len(sys.argv)>4 else 20
rows = []
for k in set(a)|set(b):
    dv = [(b[k][i]-a[k][i])/K for i in range(5)]
    if any(abs(x)>=1 for x in dv): rows.append((dv,k))
rows.sort(key=lambda r:-r[0][0])
tot=[sum(r[0][i] for r in rows) for i in range(5)]
print(f"{'Ir':>10} {'I1mr':>8} {'Bcm':>8} {'Bim':>7} {'D1mr':>7}  function")
if sys.argv[3]!="incl": print(f"{tot[0]:10.0f} {tot[1]:8.0f} {tot[2]:8.0f} {tot[3]:7.0f} {tot[4]:7.0f}  TOTAL")
for dv,k in rows[:int(sys.argv[5]) if len(sys.argv)>5 else 70]:
    print(f"{dv[0]:10.0f} {dv[1]:8.0f} {dv[2]:8.0f} {dv[3]:7.0f} {dv[4]:7.0f}  {k[:110]}")
