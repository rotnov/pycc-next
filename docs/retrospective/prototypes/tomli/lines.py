import sys,re,collections
def parse(path):
    d=collections.Counter(); ob=None; names={}; addr=0; pending=False
    for line in open(path):
        if line.startswith("ob="):
            m=re.match(r"ob=\((\d+)\)(?: (.*))?$", line.rstrip())
            if m.group(2): names[m.group(1)]=m.group(2)
            ob=names[m.group(1)]; continue
        if line.startswith("cob="):
            m=re.match(r"cob=\((\d+)\)(?: (.*))?$", line.rstrip())
            if m.group(2): names[m.group(1)]=m.group(2)
            continue
        if line.startswith("calls="): pending=True; continue
        c=line[0]
        if c in "0123456789+-*":
            p=line.split(); a=p[0]
            if a.startswith("0x"): addr=int(a,16)
            elif a[0]=="+": addr+=int(a[1:])
            elif a[0]=="-": addr-=int(a[1:])
            if pending: pending=False; continue
            if len(p)>2: d[(ob,addr)]+=int(p[2])
    return d
a=parse(sys.argv[1]); b=parse(sys.argv[2])
lines=collections.defaultdict(set); ins=collections.Counter(); ir=collections.Counter()
for k,v in b.items():
    dv=v-a.get(k,0)
    if dv>0:
        o=k[0].split("/")[-1]; lines[o].add(k[1]>>6); ins[o]+=1; ir[o]+=dv/20
for o in sorted(lines,key=lambda o:-len(lines[o])):
    print(f"{o[:60]:60} distinct 64B lines {len(lines[o]):6}  = {len(lines[o])*64/1024:7.1f} KB; distinct instrs {ins[o]:6}; Ir/iter {ir[o]:9.0f}")
