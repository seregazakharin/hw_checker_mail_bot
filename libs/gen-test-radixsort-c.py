#!/usr/bin/env python3

import random
import sys


RANGE = 1000


def putarray(array, file):
    WIDTH = 80 // 6
    while array:
        print(*map(lambda n: f'{n:5}', array[:WIDTH]), file=file)
        array = array[WIDTH:]


RANGES = {
    's': (-100, 100),
    'b': (-10**6, +10**6),
    'h': (-2**31, 2**31 - 1),
}

param = sys.argv[-1]

if param[0] in RANGES:
    minmax = RANGES[param[0]]
    param = param[1:]
else:
    minmax = RANGES['h']

if param.isdigit():
    nelems = int(param)
else:
    nelems = int(1.5**random.randint(1, 30))

array = [random.randint(*minmax) for _ in range(nelems)]

with open('input.txt', 'w') as f:
    print(nelems, file=f)
    putarray(array, f)

array.sort()

with open('expected-output.txt', 'w') as f:
    putarray(array, f)
