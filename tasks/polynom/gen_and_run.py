#!/usr/bin/env python3

import random
import sys

MIN = -2**63
MAX = 2**63 - 1

def randlong():
    return random.randint(MIN, MAX)

def randsmall():
    return random.randint(-100, 100)

def randtiny():
    return random.randint(-3, 3)

def truncate64(n):
    b = n.to_bytes(1000, 'little', signed=True)[:8]
    return int.from_bytes(b, 'little', signed=True)

def gen(n, rand):
    x = rand()
    coefs = [0]
    while coefs[0] == 0:
        coefs = [rand() for _ in range(n+1)]

    res = 0
    for c in coefs:
        res = res * x + c

    der = 0
    for c in coefs[:-1]:
        der = der * x + n * c
        n -= 1
    return x, coefs, res, der

def no_overflow(f):
    valid = lambda x: MIN <= x <= MAX
    def newf(n, rand):
        while True:
            x, coefs, res, der = f(n, rand)
            if valid(res) and valid(der):
                return x, coefs, res, der
    return newf


if len(sys.argv) == 2 and sys.argv[1] == 'tiny':
    n = random.randint(2, 5)
    rand = randtiny
    gen = no_overflow(gen)
elif len(sys.argv) == 2 and sys.argv[1] == 'small':
    n = random.randint(5, 10)
    rand = randsmall
    gen = no_overflow(gen)
else:
    n = random.randint(10, 100)
    rand = randlong

x, coefs, res, der = gen(n, rand)

with open('input.txt', 'w') as f:
    print(n, file=f)
    print(x, file=f)
    print(*coefs, file=f)

with open('expected-output.txt', 'w') as f:
    print(truncate64(res), truncate64(der), file=f)
