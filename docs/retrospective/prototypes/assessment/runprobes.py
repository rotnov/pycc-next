import subprocess, sys, os, glob, re, json
P="/home/user/pycc-next/target/release/pycc"; PY="/root/.local/bin/python3.15"
env=dict(os.environ, LLVM_SYS_221_PREFIX="/usr/lib/llvm-22", PATH=os.path.dirname(PY)+":"+os.environ["PATH"])
os.makedirs("out", exist_ok=True)
res={}
extra=sys.argv[2:] 
for f in sorted(glob.glob(sys.argv[1]+"/*.py")):
    name=os.path.basename(f)[:-3]
    ref=subprocess.run([PY,f],capture_output=True,text=True,timeout=60)
    b=subprocess.run([P,"build",f,"-o",f"out/{name}"]+extra,capture_output=True,text=True,env=env,timeout=300)
    if b.returncode!=0:
        codes=re.findall(r"error\[([A-Z]\d+)\]: (.*)", b.stderr)
        res[name]=("REFUSED", [f"{c}: {m[:110]}" for c,m in codes[:3]] or [b.stderr.strip()[-200:]])
        continue
    r=subprocess.run([f"./out/{name}"],capture_output=True,text=True,timeout=60)
    if r.stdout==ref.stdout and r.returncode==ref.returncode:
        res[name]=("OK",[])
    else:
        res[name]=("MISMATCH",[f"rc {r.returncode} vs {ref.returncode}", r.stdout[-300:], r.stderr[-300:], "REF:", ref.stdout[-300:]])
n={}
for k,(s,d) in res.items():
    n[s]=n.get(s,0)+1
    print(k,s)
    for x in d: print("     ",x)
print(n)
