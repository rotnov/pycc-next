import re,sys
names=sys.argv[3].split(',')
mode=sys.argv[4] if len(sys.argv)>4 else 'range'
out=[];n=0;on=False;pfx=sys.argv[7] if len(sys.argv)>7 else ""
for l in open(sys.argv[1]).read().split('\n'):
    out.append(l)
    if l.startswith(sys.argv[5]+':'): on=True
    if l.startswith(sys.argv[6]+':'): on=False
    if not on: continue
    m=re.match(r'\s*(%\S+) = load i64, ptr %(\w+), align',l)
    if m and m.group(2) in names and m.group(1).startswith("%old"):
        n+=1;x=m.group(1)
        out+=[f'  %ao_t{pfx}{n} = and i64 {x}, 3',f'  %ao_c{pfx}{n} = icmp ne i64 %ao_t{pfx}{n}, 0',f'  %ao_z{pfx}{n} = icmp eq i64 {x}, 0',f'  %ao_o{pfx}{n} = or i1 %ao_c{pfx}{n}, %ao_z{pfx}{n}',f'  call void @llvm.assume(i1 %ao_o{pfx}{n})']
        continue
    if m and m.group(2) in names and not m.group(1).startswith("%old") and "epilogue" not in m.group(1):
        n+=1;x=m.group(1)
        out+=[f'  %as_t{pfx}{n} = and i64 {x}, 1',f'  %as_c{pfx}{n} = icmp ne i64 %as_t{pfx}{n}, 0',f'  call void @llvm.assume(i1 %as_c{pfx}{n})']
        if mode=='range':
            out+=[f'  %as_lo{pfx}{n} = icmp sge i64 {x}, 1',f'  call void @llvm.assume(i1 %as_lo{pfx}{n})',f'  %as_hi{pfx}{n} = icmp sle i64 {x}, 4398046511105',f'  call void @llvm.assume(i1 %as_hi{pfx}{n})']
s='\n'.join(out)
if 'declare void @llvm.assume' not in s: s+='\ndeclare void @llvm.assume(i1)\n'
open(sys.argv[2],'w').write(s)
