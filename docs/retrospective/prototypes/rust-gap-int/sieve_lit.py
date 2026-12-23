def count_primes(limit: int) -> int:
    is_prime = [True] * (limit + 1)
    count = 0
    for j in range(0, limit + 1, 1):
        is_prime[j] = False
    for j in range(0, limit + 1, 1):
        is_prime[j] = False
    return count


total = 0
for _ in range(5):
    total += count_primes(2_000_000)
print(total)
