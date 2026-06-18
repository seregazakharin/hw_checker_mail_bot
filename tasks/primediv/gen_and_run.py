#!/usr/bin/env python3

import random
import sys


MIN = -2**31
MAX = 2**31 - 1


def divisors(n):
    n = abs(n)
    while n % 2 == 0:
        yield 2
        n //= 2
    d = 3
    while d*d <= n:
        if n % d == 0:
            yield d
            n //= d
        else:
            d += 2
    yield n


def maxdiv(n):
    return max(divisors(n))


def genx(min_, max_):
    x = 0
    while x == 0:
        x = random.randint(min_, max_)
    return x


if len(sys.argv) > 1 and sys.argv[1] == 'small':
    x = genx(-100000, 100000)
    div = maxdiv(x)
elif len(sys.argv) > 1 and sys.argv[1] == 'min':
    x = MIN
    div = maxdiv(x)
elif len(sys.argv) > 1 and sys.argv[1] == 'max':
    x = MAX
    div = maxdiv(x)
elif len(sys.argv) > 1 and sys.argv[1] == 'qmax':
    x = 46337 ** 2
    div = maxdiv(x)
elif len(sys.argv) > 1 and sys.argv[1] == 'p':
    x, div = 1, 2
    while div != abs(x):
        x = genx(MIN, MAX)
        div = maxdiv(x)
elif len(sys.argv) > 1 and sys.argv[1] == 'c':
    x, div = 1, 1
    while div == abs(x):
        x = genx(MIN, MAX)
        div = maxdiv(x)
else:
    x = genx(MIN, MAX)
    div = maxdiv(x)


with open('input.txt', 'w') as f:
    print(x, file=f)

with open('expected-output.txt', 'w') as f:
    print(div, file=f)
