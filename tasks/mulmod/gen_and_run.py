#!/usr/bin/env python3

import random
import sys


def randlong():
    return random.randint(0, 2**63-1)


def randmid():
    return random.randint(0, 2**40-1)


def randsmall():
    return random.randint(0, 2**31-1)


C1 = [2000000000000000000,
      3000000000000000000,
      5000000000000000000]

C2 = [3105701647597925722,
      4999738698666759910,
      6485832086901542432]


def gen(rand):
    if type(rand) is list:
        a, b, m = rand
    else:
        a = rand()
        b = rand()
        m = rand()

    with open('input.txt', 'w') as f:
        print(a, file=f)
        print(b, file=f)
        print(m, file=f)

    with open('expected-output.txt', 'w') as f:
        print(a * b % m, file=f)


if len(sys.argv) >= 2 and sys.argv[1] == 'c1':
    gen(C1)
elif len(sys.argv) >= 2 and sys.argv[1] == 'c2':
    gen(C2)
elif len(sys.argv) >= 2 and sys.argv[1] == 'small':
    gen(randsmall)
elif len(sys.argv) >= 2 and sys.argv[1] == 'mid':
    gen(randmid)
else:
    gen(randlong)
