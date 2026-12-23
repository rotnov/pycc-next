import math

def main() -> None:
    f = 1
    for i in range(1, 40):
        f *= i
    print(f, 2 ** 200, pow(3, 1000, 10 ** 9 + 7), math.gcd(f, 2 ** 70), f.bit_length())
    print(-7 // 2, -7 % 2, 7 // -2, divmod(-7, 2), int("123456789012345678901234567890") + 1)
    print(hex(255), bin(5), oct(8), int("ff", 16), round(2.5), round(3.5), round(2.675, 2), 1e16 + 1)

main()
