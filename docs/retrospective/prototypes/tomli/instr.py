"""instr.py OUT1 OUT21 SO FUNC_SUBSTR [K]: per-instruction self Ir of functions matching, (N21-N1)/K, joined with objdump."""
import sys, re, subprocess, collections
def parse(path, want):
    names={}
    def nm(s):
        m=re.match(r"\((\d+)\)(?: (.*))?$", s)
        if m.group(2) is not None: names[m.group(1)]=m.group(2)
        return names[m.group(1)]
    self_ir=collections.defaultdict(lambda: collections.defaultdict(int))
    calls=collections.defaultdict(lambda: collections.defaultdict(lambda:[0,0]))
    fn=None; cfn=None; addr=0; pending=None
    for line in open(path):
        line=line.rstrip("\n")
        if not line: continue
        c=line[0]
        if line.startswith("fn="): fn=nm(line[3:]); continue
        if line.startswith("cfn="): cfn=nm(line[4:]); continue
        if line.startswith(("fl=","fi=","fe=","ob=","cob=","cfi=","cfl=")):
            # register names for compression consistency (separate namespaces, ignore)
            continue
        if line.startswith("calls="):
            pending=int(line.split()[0][6:]); continue
        if c in "0123456789+-*":
            p=line.split()
            a=p[0]
            if a.startswith("0x"): addr=int(a,16)
            elif a[0]=="+": addr+=int(a[1:])
            elif a[0]=="-": addr-=int(a[1:])
            ir=int(p[2]) if len(p)>2 else 0
            if pending is not None:
                if fn and want in fn:
                    e=calls[fn][(addr,cfn)]; e[0]+=pending; e[1]+=ir
                pending=None
            elif fn and want in fn:
                self_ir[fn][addr]+=ir
    return self_ir, calls
o1,o21,so,want=sys.argv[1:5]; K=int(sys.argv[5]) if len(sys.argv)>5 else 20
s1,c1=parse(o1,want); s2,c2=parse(o21,want)
dis=subprocess.run(["objdump","-d","--no-show-raw-insn","-M","intel",so],capture_output=True,text=True).stdout
asm={}
for l in dis.splitlines():
    m=re.match(r"\s*([0-9a-f]+):\s+(.*)$", l)
    if m: asm[int(m.group(1),16)]=m.group(2)
for fn in s2:
    tot=sum(s2[fn].values())-sum(s1.get(fn,{}).values())
    print(f"=== {fn}: self Ir/iter {tot/K:.0f}")
    callmap=collections.defaultdict(list)
    for (a,cf),(n,ir) in c2[fn].items():
        n0,ir0=c1.get(fn,{}).get((a,cf),(0,0))
        if n-n0: callmap[a].append((cf,(n-n0)/K,(ir-ir0)/K))
    for a in sorted(s2[fn]):
        d=(s2[fn][a]-s1.get(fn,{}).get(a,0))/K
        if d==0 and a not in callmap: continue
        cs=" ".join(f"<<{cf[:70]} x{n:.0f} incl {ir:.0f}>>" for cf,n,ir in callmap.get(a,[]))
        print(f"{d:9.1f}  {a:x}: {asm.get(a,'?')[:90]} {cs}")
