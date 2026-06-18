#!/usr/bin/env python3

import random
import sys


MAX_DIGITS = 200


rand_digit = lambda: random.choice(("0", "01", "01"))
interleave = lambda: "01"


def gen_number(left, right, gen_digit):
    n = random.randint(left, right)
    if n == 1:
        return random.choice("01")
    else:
        result = "1"
        while len(result) < n:
            result += gen_digit()
        return result[:MAX_DIGITS]


def tofib(x):
    n, c = 2, 1  # next, cur
    res = ""
    while x >= n:
        n, c = n + c, n
    while n > 1:
        if x >= c:
            res += "1"
            x -= c
        else:
            res += "0"
        n, c = c, n - c
    return res


def fromfib(fx):
    n, c = 2, 1
    res = 0
    while fx != "0" and fx != "":
        if fx[-1] == "1":
            res += c
        n, c = n + c, n
        fx = fx[:-1]
    return res


param = sys.argv[-1]

gen_digit = rand_digit
if param[:1] == "i":
    param = param[1:]
    gen_digit = interleave

try:
    if "-" in param:
        left, right = param.split("-")
    else:
        left, right = "1", param
    left, right = sorted(map(int, (left, right)))
    left = max(1, min(left, MAX_DIGITS))
    right = max(1, min(right, MAX_DIGITS))
except ValueError:
    left, right = 1, MAX_DIGITS

for _ in range(20):
    arg = gen_number(left, right, gen_digit)
    res = tofib(fromfib(arg) + 1)
    if len(res) < MAX_DIGITS:
        break

with open("input-args.txt", "w") as fin:
    print(arg, file=fin)

with open("expected-output.txt", "w") as fout:
    print(res, file=fout)

with open("comment.txt", "w") as fc:
    print(arg, "=", fromfib(arg), file=fc)
    print(res, "=", fromfib(res), file=fc)
