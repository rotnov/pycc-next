import sys, time
sys.path.insert(0, sys.argv[1])
import tomli
doc = '''
title = "TOML Example"
[owner]
name = "Tom Preston-Werner"
dob = 1979-05-27T07:32:00-08:00
[database]
enabled = true
ports = [ 8000, 8001, 8002 ]
data = [ ["delta", "phi"], [3.14] ]
temp_targets = { cpu = 79.5, case = 72.0 }
[servers]
[servers.alpha]
ip = "10.0.0.1"
role = "frontend"
[servers.beta]
ip = "10.0.0.2"
role = "backend"
''' + "\n".join(f'[[item]]\nname = "n{i}"\nvalue = {i}\nratio = {i}.5\ntags = ["a", "b", "c"]\nnested = {{ x = {i}, y = "s" }}' for i in range(200))
ref = tomli.loads(doc)
b = 1e9
for _ in range(15):
    t = time.perf_counter()
    for _ in range(20): tomli.loads(doc)
    b = min(b, time.perf_counter() - t)
print(sys.argv[1], f"{b/20*1000:.3f} ms/loads", len(ref["item"]), tomli.__file__.rsplit('/',1)[-1], getattr(tomli.loads,'__module__',None))
