#!/usr/bin/env python3

import random
import sys


def putarray(array, file):
    WIDTH = 80 // 6
    while array:
        print(*map(lambda n: f'{n:5}', array[:WIDTH]), file=file)
        array = array[WIDTH:]


param = sys.argv[-1]

if param[0] == 'o':
    RANGE = 1
    param = param[1:]
elif param[0] == 'f':
    RANGE = 3
    param = param[1:]
elif param[0] == 's':
    RANGE = 100
    param = param[1:]
elif param[0] == 'b':
    RANGE = 1000
    param = param[1:]
else:
    RANGE = 1000

if param.isdigit():
    nelems = int(param)
else:
    nelems = int(1.5**random.randint(1, 30))

array = [random.randint(-RANGE, +RANGE) for _ in range(nelems)]

with open('input.txt', 'w') as f:
    print(nelems, file=f)
    putarray(array, f)

array.sort(key=abs)

with open('expected-output.txt', 'w') as f:
    putarray(array, f)
