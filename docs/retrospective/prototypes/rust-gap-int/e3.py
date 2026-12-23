import re,sys
T=open(sys.argv[1]).read()
PROF=re.search(r'^(!\d+) = !\{!"branch_weights", i32 2000, i32 1\}',T,re.M).group(1)
L=T.split('\n')
out=[];i=0;n=0;pend={}
cur=None
while i<len(L):
    l=L[i]
    mlab=re.match(r'^([\w.]+):',l)
    if mlab:
        cur=mlab.group(1)
        out.append(l)
        if cur in pend:
            out.append(pend.pop(cur))
        i+=1;continue
    m=re.match(r'\s*(%index_negative\d*) = icmp slt i64 (%\S+), 0$',l)
    if m and i+4<len(L):
        m1=re.match(r'\s*(%index_from_end\d*) = add i64 (%\S+), (%\S+)$',L[i+1])
        m2=re.match(r'\s*(%index_position\d*) = select',L[i+2])
        m3=re.match(r'\s*(%index_in_range\d*) = icmp ult i64 (%\S+), (%\S+)$',L[i+3])
        m4=re.match(r'\s*br i1 (%\S+), label %(\S+), label %(\S+)',L[i+4])
        if m1 and m2 and m3 and m4:
            n+=1;idx=m.group(2);ln=m1.group(3);pos=m2.group(1);ok=m4.group(2);bad=m4.group(3)
            out+=[f'  %e3fast{n} = icmp ult i64 {idx}, {ln}',f'  br i1 %e3fast{n}, label %{ok}, label %e3neg{n}, !prof '+PROF,'',f'e3neg{n}:',
                  f'  %e3fe{n} = add i64 {idx}, {ln}',f'  %e3ok{n} = icmp ult i64 %e3fe{n}, {ln}',f'  br i1 %e3ok{n}, label %{ok}, label %{bad}']
            pend[ok]=f'  {pos} = phi i64 [ {idx}, %{cur} ], [ %e3fe{n}, %e3neg{n} ]'
            i+=5;continue
    out.append(l);i+=1
print(n,'rewritten',file=sys.stderr)
open(sys.argv[2],'w').write('\n'.join(out))
