import json, pathlib, subprocess, sys, ast, re, collections, os
B = pathlib.Path(__file__).resolve().parent
P = "/home/user/pycc-next/target/release/pycc"
pkroot = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else B / "pk"
outroot = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else B / "out"
names = sys.argv[3:] or "tomli tomli_w packaging idna h11 humanize iniconfig markupsafe itsdangerous semver wcwidth pathspec".split()
allrows = []
for n in names:
    root = pkroot / n
    files = sorted(str(p.relative_to(root)) for p in (root / n).rglob("*.py"))
    nfunc = 0
    for f in files:
        t = ast.parse((root / f).read_text(encoding="utf-8"))
        nfunc += sum(isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef)) for x in ast.walk(t))
    seen = {}; okfiles = 0; crashed = []
    for f in files:
        try:
            r = subprocess.run([P, "check", "--error-format", "json", f], cwd=root, capture_output=True, text=True, timeout=600)
        except subprocess.TimeoutExpired:
            crashed.append((f, "timeout")); continue
        own = 0
        for line in (r.stdout + r.stderr).splitlines():
            if not line.startswith("{"):
                if "panicked" in line or "internal" in line.lower(): crashed.append((f, line[:200]))
                continue
            d = json.loads(line)
            if d.get("severity") != "error": continue
            sp = (d.get("spans") or [{}])[0]
            k = (sp.get("file"), sp.get("line"), sp.get("col"), d["code"], d["message"])
            seen[k] = d
            if sp.get("file") == f: own += 1
        if r.returncode not in (0, 1): crashed.append((f, f"rc={r.returncode} " + r.stderr[-200:]))
        if r.returncode == 0: okfiles += 1
    od = outroot / n; od.mkdir(parents=True, exist_ok=True)
    try:
        b = subprocess.run([P, "build", n, "--ext", "--select", "all", "-o", str(od / n)], cwd=root, capture_output=True, text=True, timeout=1200)
        brc = b.returncode; btxt = b.stdout + b.stderr
    except subprocess.TimeoutExpired:
        brc = "timeout"; btxt = ""
    (od / "build.txt").write_text(btxt)
    berr = len(re.findall(r"^error\[", btxt, re.M))
    bfail = re.findall(r"^pycc: (\S+): failed", btxt, re.M); bok = re.findall(r"^pycc: (\S+): built", btxt, re.M)
    (od / "diags.json").write_text(json.dumps([{"file": k[0], "line": k[1], "col": k[2], "code": k[3], "message": k[4]} for k in sorted(seen, key=lambda k: (str(k[0]), k[1] or 0))], indent=0))
    files_with = len({k[0] for k in seen})
    print(f"{n}: files={len(files)} funcs={nfunc} diags={len(seen)} files_with_diag={files_with} check_ok_files={okfiles} build_rc={brc} build_errors={berr} mods_built={len(bok)} mods_failed={len(bfail)} crashed={crashed[:3]}", flush=True)
