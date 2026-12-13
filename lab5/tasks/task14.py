"""Задание 14. Факторизация числа.

Классический перебор делителей — учебная модель задачи, которую
квантовый алгоритм Шора решает за полиномиальное время.
"""

import math


def factorize(n):
    """Список простых множителей числа n (с повторениями)."""
    if n < 2:
        raise ValueError("n должно быть не меньше 2")

    factors = []
    divisor = 2
    while divisor * divisor <= n:
        while n % divisor == 0:
            factors.append(divisor)
            n //= divisor
        divisor += 1 if divisor == 2 else 2
    if n > 1:
        factors.append(n)
    return factors


def is_prime(n):
    """Проверка простоты через факторизацию (для малых чисел)."""
    return n >= 2 and len(factorize(n)) == 1


def run():
    for n in (15, 21, 91, 433, 1121):
        factors = factorize(n)
        print("{} = {}".format(n, " x ".join(map(str, factors))))
    print("\n127-битное число требует порядка sqrt(n) ~ 2^63 проверок:")
    print("  sqrt(2^127) ~ {:.3e}".format(math.sqrt(2 ** 127)))
