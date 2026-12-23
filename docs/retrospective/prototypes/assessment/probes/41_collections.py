from collections import Counter, defaultdict, OrderedDict, deque

def main() -> None:
    c = Counter("mississippi")
    print(c.most_common(2), c["s"], sum(c.values()))
    dd: defaultdict[str, list[int]] = defaultdict(list)
    for i, w in enumerate(["a", "b", "a"]):
        dd[w].append(i)
    print(dict(dd), sorted(dd))
    od: OrderedDict[str, int] = OrderedDict()
    od["z"] = 1; od["a"] = 2
    od.move_to_end("z")
    dq: deque[int] = deque(maxlen=3)
    for i in range(5):
        dq.append(i)
    dq.appendleft(9); dq.rotate(1)
    print(list(od), list(dq), dq[0])

main()
