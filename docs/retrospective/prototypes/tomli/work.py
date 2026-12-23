import os, sys
sys.path.insert(0, sys.argv[1])
import tomli
with open(os.path.join(sys.argv[1], "benchmark", "data.toml"), "rb") as f:
    doc = f.read().decode()
for _ in range(int(sys.argv[2])):
    tomli.loads(doc)
