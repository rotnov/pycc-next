def fib(n: int) -> int:
    acc = 0
    while n >= 2:
        acc += fib(n - 1)
        n -= 2
    return acc + n


print(fib(32))
