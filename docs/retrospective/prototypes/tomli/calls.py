"""calls.py OUT1 OUT21 [K] [callerfilter]: per-callee call count and inclusive Ir per iteration, from callers matching filter"""
import sys, re, collections
def parse(path, filt):
    names={}
    def nm(s):
        m=re.match(r"\((\d+)\)(?: (.*))?$", s)
        if m.group(2) is not None: names[m.group(1)]=m.group(2)
        return names[m.group(1)]
    agg=collections.defaultdict(lambda:[0,0]); fn=cfn=None; pending=None
    for line in open(path):
        if line.startswith("fn="): fn=nm(line[3:].rstrip()); continue
        if line.startswith("cfn="): cfn=nm(line[4:].rstrip()); continue
        if line.startswith("calls="): pending=int(line.split()[0][6:]); continue
        if pending is not None:
            p=line.split()
            if len(p)>2 and (filt is None or re.search(filt, fn)):
                e=agg[cfn]; e[0]+=pending; e[1]+=int(p[2])
            pending=None
    return agg
K=int(sys.argv[3]) if len(sys.argv)>3 else 20
filt=sys.argv[4] if len(sys.argv)>4 else None
a=parse(sys.argv[1],filt); b=parse(sys.argv[2],filt)
rows=[]
for k in b:
    n=(b[k][0]-a.get(k,[0,0])[0])/K; ir=(b[k][1]-a.get(k,[0,0])[1])/K
    if n>=1: rows.append((ir,n,k))
rows.sort(reverse=True)
print(f"{'incl Ir':>10} {'calls':>8} {'Ir/call':>8}  callee")
for ir,n,k in rows[:int(sys.argv[5]) if len(sys.argv)>5 else 80]:
    print(f"{ir:10.0f} {n:8.0f} {ir/n:8.0f}  {k[:100]}")
