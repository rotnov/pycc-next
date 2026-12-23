import sys

def main(argv: list[str]) -> int:
    n = int(argv[1]) if len(argv) > 1 else 5
    print(sum(range(n)), file=sys.stdout)
    print("warn", file=sys.stderr)
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
