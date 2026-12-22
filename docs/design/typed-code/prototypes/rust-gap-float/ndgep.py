import re,sys
src,dst=sys.argv[1:3]
L=open(src).read().split('\n')
defs={}
out=[];n=0
for l in L:
    if l.startswith('define'): defs={}
    m=re.match(r'\s+(%[\w.]+) = (add|mul) i64 (\S+), (\S+)$',l)
    if m: defs[m.group(1)]=(m.group(2),m.group(3),m.group(4))
    m=re.match(r'(\s+)(%nd_element[\w.]*) = getelementptr i8, ptr (\S+), i64 (%[\w.]+)$',l)
    if m and m.group(4) in defs and defs[m.group(4)][0]=='add':
        ind,el,D,off=m.groups(); _,prev,sc=defs[off]
        if sc in defs and defs[sc][0]=='mul':
            _,pos,stri=defs[sc]; t=el[1:]
            out+= [f'{ind}%{t}.se = ashr exact i64 {stri}, 3', f'{ind}%{t}.si = mul i64 {pos}, %{t}.se',
                   f'{ind}%{t}.row = getelementptr i8, ptr {D}, i64 {prev}', f'{ind}{el} = getelementptr double, ptr %{t}.row, i64 %{t}.si']
            n+=1; continue
    out.append(l)
open(dst,'w').write('\n'.join(out)); print('rewrote',n)
