#!/usr/bin/env python3

import random
import sys

if len(sys.argv) >= 2 and sys.argv[1][0] == 'q':
    number = int(sys.argv[1][1:])
else:
    power = random.randint(1, 63)
    number = random.randint(0, 2**power - 1)

fibs = [2, 1]
while fibs[0] < 2**64:
    fibs = [fibs[0] + fibs[1]] + fibs

result = ''
rest = number
for digit in fibs:
    if rest >= digit:
        result += '1'
        rest -= digit
    else:
        result += '0'

while len(result) > 1 and result[0] == '0':
    result = result[1:]

with open('input.txt', 'w') as f:
    print(number, file=f)

with open('expected-output.txt', 'w') as f:
    print(result, file=f)
