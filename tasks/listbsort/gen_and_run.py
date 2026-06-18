#!/usr/bin/env python3

import random
import sys


VOWELS = 'aeiouy'
CONSONANTS = 'bcdfghjklmnpqrstvwxz'
MAXLINE = 79


def parsenum(val, maxval):
    if val == 'max':
        return maxval

    try:
        return min(int(float(val)), maxval)
    except ValueError:
        return gen_exp_in_range(maxval)


def gen_exp_in_range(maxval):
    res = 0
    while not (1 <= res <= maxval):
        res = int(random.expovariate(1/maxval**0.5))
    return res


def gen_line(length):
    result = ''
    while result == '':
        while len(result) < length:
            v = random.choice(VOWELS)
            c = random.choice(CONSONANTS)
            result += random.choice([v, c, v + c, c + v] + [' '] * 2)

        result = result.strip()[:length].strip()
    return result;


param = sys.argv[-1]
length = parsenum(param, MAXLINE)
line = gen_line(length)


with open('input.txt', 'w') as f:
    print(line, file=f)

with open('expected-output.txt', 'w') as f:
    print(*sorted(line.split(), key=len), file=f)
