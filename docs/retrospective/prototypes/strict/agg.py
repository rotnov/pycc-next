import re, pathlib, sys, collections, json
B = pathlib.Path(__file__).resolve().parent
out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else B / "out"
def norm(m):
    m = re.sub(r"`[^`]*`", "`_`", m)
    m = re.sub(r"\b\d+\b", "N", m)
    return m[:110]
allk = collections.defaultdict(list)
for d in sorted(out.iterdir()):
    t = (d / "build.txt").read_text()
    seen = set()
    for m in re.finditer(r"^error\[(\w+)\]: (.*)\n\s*--> ([^:\n]+):(\d+):(\d+)", t, re.M):
        seen.add((m[3], int(m[4]), int(m[5]), m[1], m[2]))
    json.dump(sorted(seen), open(d / "bdiags.json", "w"), indent=0)
    noloc = len(re.findall(r"^error", t, re.M)) - len(re.findall(r"^error\[(\w+)\]: (.*)\n\s*--> ", t, re.M))
    fails = re.findall(r"^pycc: (\S+): failed", t, re.M); ok = re.findall(r"^pycc: (\S+): built", t, re.M)
    print(f"{d.name}: unique={len(seen)} files_with={len({s[0] for s in seen})} noloc={noloc} built={len(ok)} failed={len(fails)}")
    for s in seen: allk[(s[3], norm(s[4]))].append((d.name, s))
print()
for k, v in sorted(allk.items(), key=lambda kv: (-len({x[0] for x in kv[1]}), -len(kv[1]))):
    pk = sorted({x[0] for x in v}); ex = v[0][1]
    print(f"{len(v):4} {len(pk):2}pk {k[0]} {k[1]}\n       e.g. {ex[0]}:{ex[1]} | {','.join(pk)}")
