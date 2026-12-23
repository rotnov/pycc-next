import ast, pathlib, sys, collections, json
B = pathlib.Path(__file__).resolve().parent
names = "tomli tomli_w packaging idna h11 humanize iniconfig markupsafe itsdangerous semver wcwidth pathspec".split()
BADSTR = {"partition","rpartition","rsplit","isidentifier","rjust","removeprefix","removesuffix","casefold","title","capitalize","expandtabs","translate","encode","decode","isascii","isprintable","maketrans","format_map"}
CONT = {"list","dict","set","frozenset","tuple","List","Dict","Set","Tuple","FrozenSet","Sequence","Iterable","Iterator","Mapping","MutableMapping","Collection","Generator","Callable","Optional","Union","AbstractSet","MutableSequence","Iterable","bytes","type","Type","Literal","IO"}
OKDEC = {"property","staticmethod","classmethod","dataclass","overload","cache","lru_cache","abstractmethod","setter"}
def name_of(n):
    if isinstance(n, ast.Name): return n.id
    if isinstance(n, ast.Attribute): return n.attr
    if isinstance(n, ast.Call): return name_of(n.func)
    if isinstance(n, ast.Subscript): return name_of(n.value)
    return ""
def ann_nodes(a):
    if isinstance(a, ast.Constant) and isinstance(a.value, str):
        try: a = ast.parse(a.value, mode="eval").body
        except SyntaxError: return []
    return list(ast.walk(a))
def ann_feats(a):
    f = set()
    if a is None: return f
    for n in ann_nodes(a):
        if isinstance(n, ast.Name) and n.id in ("Any",): f.add("Any")
        if isinstance(n, ast.Attribute) and n.attr == "Any": f.add("Any")
        if isinstance(n, ast.Name) and n.id == "object": f.add("object")
        if isinstance(n, (ast.Name, ast.Attribute)) and name_of(n) in ("bytes","bytearray","AnyStr"): f.add("bytes")
        if isinstance(n, (ast.Name, ast.Attribute)) and name_of(n) in CONT: f.add("container")
        if isinstance(n, ast.Attribute): f.add("qualified")
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.BitOr):
            sides = [n.left, n.right]
            isnone = [isinstance(s, ast.Constant) and s.value is None for s in sides]
            if any(isnone) and not isinstance(sides[1 - isnone.index(True)], ast.BinOp): f.add("optional")
            else: f.add("union")
            f.add("container")
        if isinstance(n, ast.Subscript) and name_of(n.value) == "Union": f.add("union")
        if isinstance(n, ast.Subscript) and name_of(n.value) == "Optional": f.add("optional")
    return f
tot = {}
for n in names:
    c = collections.Counter(); root = B / "pk" / n
    for p in root.rglob("*.py"):
        t = ast.parse(p.read_text(encoding="utf-8"))
        parents = {}
        for node in ast.walk(t):
            for ch in ast.iter_child_nodes(node): parents[ch] = node
        for node in ast.walk(t):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                c["functions"] += 1
                par = parents.get(node)
                args = node.args
                allargs = args.posonlyargs + args.args + args.kwonlyargs + ([args.vararg] if args.vararg else []) + ([args.kwarg] if args.kwarg else [])
                fs = set()
                for a in allargs: fs |= ann_feats(a.annotation)
                fs |= ann_feats(node.returns)
                for k in fs: c["fn_sig_" + k] += 1
                public = not node.name.startswith("_") or (node.name.startswith("__") and node.name.endswith("__"))
                toplevel = isinstance(par, ast.Module) or (isinstance(par, ast.ClassDef) and not par.name.startswith("_") and isinstance(parents.get(par), ast.Module))
                if public and toplevel and not any(name_of(d) == "overload" for d in node.decorator_list):
                    c["public_fns"] += 1
                    if "container" in fs: c["public_fns_container_sig(C0003)"] += 1
                if args.vararg or args.kwarg: c["def_varargs_kwargs"] += 1
                if isinstance(par, (ast.FunctionDef, ast.AsyncFunctionDef)): c["nested_def"] += 1
                if isinstance(node, ast.AsyncFunctionDef): c["async_def"] += 1
                for d in node.decorator_list:
                    dn = name_of(d)
                    if dn == "overload": c["overload"] += 1
                    elif dn == "property" or dn == "setter": c["property"] += 1
                    elif dn not in OKDEC: c["fn_decorator_other"] += 1; c["dec:" + dn] += 1
                    elif dn in ("cache", "lru_cache"): c["lru_cache"] += 1
            elif isinstance(node, ast.ClassDef):
                c["classes"] += 1
                bases = [name_of(b) for b in node.bases]
                if any(isinstance(b, ast.Attribute) for b in node.bases): c["base_attr_expr"] += 1
                if node.keywords: c["class_kw(metaclass)"] += 1
                if "NamedTuple" in bases: c["NamedTuple"] += 1
                if "TypedDict" in bases: c["TypedDict"] += 1
                if "Protocol" in bases: c["Protocol"] += 1
                if "Generic" in bases: c["Generic"] += 1
                if any(b in ("Enum","IntEnum","StrEnum","Flag","IntFlag") for b in bases): c["Enum"] += 1
                if any(b in ("str","int","dict","list","tuple","bytes","float","set","frozenset") for b in bases): c["inherit_builtin"] += 1
                isexc = any(b.endswith("Error") or b.endswith("Exception") or b.endswith("Warning") for b in bases)
                if isexc:
                    c["exception_classes"] += 1
                    meths = {m.name for m in node.body if isinstance(m, ast.FunctionDef)}
                    if meths & {"__init__", "__str__", "__repr__", "__reduce__"} or meths: c["exception_class_with_methods"] += 1
                for d in node.decorator_list:
                    dn = name_of(d)
                    if dn == "dataclass":
                        c["dataclass"] += 1
                        if isinstance(d, ast.Call): c["dataclass_with_options"] += 1
                    else: c["class_decorator_other"] += 1
            elif isinstance(node, ast.AnnAssign):
                fs = ann_feats(node.annotation)
                for k in fs: c["annassign_" + k] += 1
                if any(isinstance(x, ast.Name) and x.id == "Final" for x in ann_nodes(node.annotation)): c["Final"] += 1
                if any(isinstance(x, (ast.Name, ast.Attribute)) and name_of(x) == "ClassVar" for x in ann_nodes(node.annotation)): c["ClassVar"] += 1
            elif isinstance(node, (ast.With, ast.AsyncWith)): c["with_stmt"] += 1
            elif isinstance(node, ast.Lambda): c["lambda"] += 1
            elif isinstance(node, ast.Constant) and isinstance(node.value, bytes): c["bytes_literal"] += 1
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                par = parents.get(node)
                if isinstance(par, (ast.FunctionDef, ast.AsyncFunctionDef)): c["import_in_function"] += 1
                if isinstance(node, ast.ImportFrom) and any(a.name == "*" for a in node.names): c["import_star"] += 1
                mod = node.module if isinstance(node, ast.ImportFrom) else None
                for a in node.names:
                    m = (mod or a.name).split(".")[0]
                    if isinstance(node, ast.ImportFrom) and node.level: continue
                    c["imp:" + m] += 1
                    if mod == "typing" or mod == "typing_extensions": c["typing:" + a.name] += 1
            elif isinstance(node, ast.Call):
                fn = node.func
                if isinstance(fn, ast.Name):
                    if fn.id in ("isinstance","issubclass"): c["isinstance"] += 1
                    if fn.id in ("getattr","hasattr","setattr","type","id","iter","next","open","callable","globals","vars","super"): c["call_" + fn.id] += 1
                    if fn.id == "TypeVar":
                        c["TypeVar"] += 1
                        if len(node.args) > 1 or node.keywords: c["TypeVar_bound_or_constrained"] += 1
                    if fn.id in ("ParamSpec","NewType","cast"): c[fn.id] += 1
                if isinstance(fn, ast.Attribute) and fn.attr in BADSTR: c["str_method_unsupported(" + fn.attr + ")"] += 1; c["str_methods_unsupported_total"] += 1
                if isinstance(fn, ast.Attribute) and isinstance(fn.value, ast.Name) and fn.value.id == "re": c["re_calls"] += 1
                if any(isinstance(a, ast.Starred) for a in node.args) or any(k.arg is None for k in node.keywords): c["call_star_args"] += 1
            elif isinstance(node, ast.Try):
                for h in node.handlers:
                    if h.name: c["except_as"] += 1
                if node.finalbody: c["try_finally"] += 1
            elif isinstance(node, ast.Raise) and node.cause is not None: c["raise_from"] += 1
            elif isinstance(node, (ast.Yield, ast.YieldFrom)): c["yield"] += 1
            elif isinstance(node, ast.GeneratorExp): c["genexp"] += 1
            elif isinstance(node, ast.Match): c["match"] += 1
            elif isinstance(node, ast.TypeAlias): c["type_stmt"] += 1
    tot[n] = c
json.dump(tot, open(B / "scan.json", "w"), indent=1)
keys = sorted({k for c in tot.values() for k in c if not k.startswith(("imp:", "typing:", "dec:", "str_method_unsupported("))})
print("feature".ljust(36) + " ".join(n[:6].rjust(6) for n in names) + "  pkgs")
for k in keys:
    print(k.ljust(36) + " ".join(str(tot[n][k]).rjust(6) for n in names) + f"  {sum(1 for n in names if tot[n][k]):3}")
for pre in ("imp:", "typing:", "dec:", "str_method_unsupported("):
    agg = collections.Counter(); pk = collections.Counter()
    for n in names:
        for k, v in tot[n].items():
            if k.startswith(pre): agg[k] += v; pk[k] += 1
    print(pre, ", ".join(f"{k[len(pre):]}={v}/{pk[k]}pk" for k, v in sorted(agg.items(), key=lambda kv: (-pk[kv[0]], -kv[1]))[:45]))
