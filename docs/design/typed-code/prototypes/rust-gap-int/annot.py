import sys,re,subprocess
cg,binf,fn=sys.argv[1:4]
thr=int(sys.argv[4]) if len(sys.argv)>4 else 1
cost={}
addr=0
for l in open(cg):
    m=re.match(r'^(0x[0-9a-f]+|[+-]\d+|\*) (\S+) (\d+)',l)
    if not m:
        if l.startswith('calls='): skip=True
        continue
    a=m.group(1)
    if a.startswith('0x'): addr=int(a,16)
    elif a=='*': pass
    else: addr+=int(a)
    if 'skip' in dir() and skip:
        skip=False; continue
    cost[addr]=cost.get(addr,0)+int(m.group(3))
out=subprocess.run(['objdump','-d','--no-show-raw-insn',binf],capture_output=True,text=True).stdout
on=False
base=None
for l in out.splitlines():
    if re.match(r'^[0-9a-f]+ <'+re.escape(fn)+'>:',l): on=True; print(l); continue
    if on:
        if not l.strip(): break
        m=re.match(r'^\s*([0-9a-f]+):\s*(.*)',l)
        if not m: continue
        a=int(m.group(1),16)
        c=cost.get(a,0) or cost.get(a+0x4000000,0) or cost.get(a+0x108000,0)
        if c>=thr or '-v' in sys.argv: print('%12d  %x: %s'%(c,a,m.group(2)))
