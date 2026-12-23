def main() -> None:
    people = [("bob", 25), ("ann", 31), ("cy", 25)]
    print(sorted(people, key=lambda p: (p[1], p[0])), sorted(people, key=lambda p: p[1], reverse=True))
    words = ["pear", "fig", "banana"]
    print(min(words, key=len), max(words, key=len), sorted(words, key=str.lower), max([], default=-1))
    xs = [3, 1, 2]
    xs.sort(reverse=True)
    xs.insert(0, 9); xs.extend([7, 7]); xs.remove(7)
    print(xs, xs.index(2), xs.count(7), xs[-2:], xs[::2], list(reversed(xs)), 9 in xs)
    del xs[0]
    xs[1:3] = [0]
    print(xs, [1, 2] + [3], [0] * 3, [1, 2] == [1, 2], [1, 2] < [1, 3])

main()
