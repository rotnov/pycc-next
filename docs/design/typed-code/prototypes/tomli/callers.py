import sys,re,collections
def parse(path, target):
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
            if len(p)>2 and re.search(target, cfn):
                e=agg[(fn,cfn)]; e[0]+=pending; e[1]+=int(p[2])
            pending=None
    return agg
a=parse(sys.argv[1],sys.argv[3]); b=parse(sys.argv[2],sys.argv[3])
rows=[((b[k][1]-a.get(k,[0,0])[1])/20,(b[k][0]-a.get(k,[0,0])[0])/20,k) for k in b]
for ir,n,k in sorted(rows,reverse=True)[:int(sys.argv[4]) if len(sys.argv)>4 else 15]:
    if n>=1: print(f"{ir:9.0f} {n:7.0f}  {k[0][:70]} -> {k[1][:40]}")
