import sys,re,subprocess,collections
f,exe,fn=sys.argv[1],sys.argv[2],sys.argv[3]
cost=collections.Counter(); cur=None; last=0; skip=False
names={}
def nm(s):
    m=re.match(r'\((\d+)\)(?: (.*))?',s)
    if m:
        if m.group(2): names[m.group(1)]=m.group(2)
        return names.get(m.group(1),s)
    return s
for line in open(f):
    line=line.rstrip('\n')
    if line.startswith('fn='): cur=nm(line[3:]); continue
    if line.startswith('cfn='): nm(line[4:]); continue
    if line.startswith('calls='): skip=True; continue
    m=re.match(r'^(0x[0-9a-f]+|\+\d+|-\d+|\*) \S+ (\d+)',line)
    if m:
        a=m.group(1)
        if a.startswith('0x'): last=int(a,16)
        elif a=='*': pass
        elif a[0]=='+': last+=int(a[1:])
        else: last-=int(a[1:])
        if skip: skip=False; continue
        if cur==fn: cost[last]+=int(m.group(2))
dis=subprocess.run(['objdump','-d','--no-show-raw-insn',exe],capture_output=True,text=True).stdout
tot=sum(cost.values()); print('total',tot)
for l in dis.splitlines():
    m=re.match(r'^\s*([0-9a-f]+):\s+(.*)',l)
    if m and int(m.group(1),16) in cost:
        print(f"{cost[int(m.group(1),16)]:>12} {m.group(1)}: {m.group(2)}")
