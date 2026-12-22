import json, sys, urllib.request, pathlib, tarfile, hashlib, ssl
ctx = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")
base = pathlib.Path(sys.argv[1])
for p in sys.argv[2:]:
    try:
        d = json.load(urllib.request.urlopen(f"https://pypi.org/pypi/{p}/json", context=ctx, timeout=60))
        u = [x for x in d["urls"] if x["packagetype"] == "sdist"][0]
        data = urllib.request.urlopen(u["url"], context=ctx, timeout=120).read()
        assert hashlib.sha256(data).hexdigest() == u["digests"]["sha256"]
        dest = base / p; dest.mkdir(parents=True)
        f = base / (p + ".tar.gz"); f.write_bytes(data)
        with tarfile.open(f) as t:
            assert all(m.isreg() or m.isdir() for m in t.getmembers()), "unsafe"
            t.extractall(dest, filter="data")
        print(p, d["info"]["version"], "ok")
    except Exception as e:
        print(p, "FAIL", e)
