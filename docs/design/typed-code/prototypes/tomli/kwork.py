import sys
sys.path.insert(0, sys.argv[1])
import kern
lines = []
for i in range(40):
    lines.append(f"# comment number {i} about the following keys")
    lines.append(f'name_{i} = "some string value {i}"')
    lines.append(f"table.sub_{i}.flag = true")
    lines.append(f"  count-{i}   =   {i * 1234567}")
    lines.append("")
doc = "\n".join(lines) + "\n"
assert kern.loads(doc) == 81, kern.loads(doc)
for _ in range(int(sys.argv[2])):
    kern.loads(doc)
print(len(doc), kern.__file__)
