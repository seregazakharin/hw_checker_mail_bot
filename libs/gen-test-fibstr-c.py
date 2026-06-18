#!/usr/bin/env python3

import random
import sys


def fibstr(n, f):
    if n == 0:
        pass
    elif n == 1:
        f.write('a')
    elif n == 2:
        f.write('b')
    else:
        fibstr(n - 2, f)
        fibstr(n - 1, f)


if len(sys.argv) >= 2 and sys.argv[1][0] == 'c':
    n = int(sys.argv[1][1:])
else:
    n = random.randint(1, 20)

with open('input.txt', 'w') as f:
    print(n, file=f)

with open('expected-output.txt', 'w') as f:
    fibstr(n, f)
