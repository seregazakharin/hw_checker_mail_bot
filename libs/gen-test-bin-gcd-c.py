#!/usr/bin/env python3

import math
import random
import sys

MAX_DIGITS = 200

def gen_number(left, right):
    n = random.randint(left, right)
    if n == 1:
        return random.choice("01")
    else:
        result = "1"
        for _ in range(1, n):
            result += random.choice("01")
        return result


try:
    param = sys.argv[-1]
    if "-" in param:
        left, right = param.split("-")
    else:
        left, right = "1", param
    left, right = sorted(map(int, (left, right)))
    left = max(1, min(left, MAX_DIGITS))
    right = max(1, min(right, MAX_DIGITS))
except ValueError:
    left, right = 1, 200

for _ in range(20):
    x = gen_number(left, right)
    y = gen_number(left, right)

    resv = math.gcd(int(x, 2), int(y, 2))
    res = bin(resv)[2:]

    if resv > 1:
        break

with open("input-args.txt", "w") as fin:
    print(x, y, file=fin)

with open("expected-output.txt", "w") as fout:
    print(res, file=fout)

with open("comment.txt", "w") as fc:
    for val in (x, y, res):
        print(val, "=", int(val, 2), file=fc)
