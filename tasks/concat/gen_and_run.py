#!/usr/bin/env python3

import random
import string
import sys


NONSPACE = ''.join(set(string.printable) - set(string.whitespace))
MAX_LEN = 49


def random_string(n):
    length = random.randint(1, n)
    return ''.join(random.choice(NONSPACE) for _ in range(length))


if len(sys.argv) >= 2 and sys.argv[1] == 'z':
    count = 0
elif len(sys.argv) >= 2 and sys.argv[1] == 'big':
    count = random.randint(1, 100500)
else:
    count = random.randint(1, 100)

strings = [random_string(MAX_LEN) for _ in range(count)]

with open('input.txt', 'w') as f:
    print(count, file=f)
    for s in strings:
        print(s, file=f)

with open('expected-output.txt', 'w') as f:
    print(''.join(strings), file=f)
