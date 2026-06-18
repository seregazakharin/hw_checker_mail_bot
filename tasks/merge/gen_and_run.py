#!/usr/bin/env python3

import random
import sys


MAX_NVALUES = 1*10**6
MAX_NARRAYS = 5*10**3
DELTA = 5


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


def rand_rising(n, delta):
    delta = delta
    next_val = 0
    result = []

    while len(result) < n:
        next_val += random.randint(0, delta)
        result.append(next_val)

    return result


randindex = lambda xs: random.randrange(len(xs))


def generate(narrays, nvalues):
    assert narrays <= nvalues

    result = rand_rising(nvalues, DELTA)
    source = iter(result)
    arrays = [[] for _ in range(narrays)]

    empty_indices = list(range(narrays))
    random.shuffle(empty_indices)

    min_len = nvalues // narrays

    while empty_indices:
        next_val = next(source)
        next_index = randindex(arrays)

        if len(arrays[next_index]) >= min_len or len(arrays[next_index]) == 0:
            next_index = empty_indices.pop()

        arrays[next_index].append(next_val)

    for next_value in source:
        arrays[randindex(arrays)].append(next_value)

    return arrays, result


param = sys.argv[-1]
if param.count('/') == 1:
    narrays, nvalues = param.split('/')
    nvalues = parsenum(nvalues, MAX_NVALUES)
    narrays = parsenum(narrays, min(nvalues, MAX_NARRAYS))
else:
    nvalues = gen_exp_in_range(MAX_NVALUES)
    narrays = gen_exp_in_range(min(nvalues, MAX_NARRAYS))


if param == 'task':
    arrays = [[10, 12, 20], [15, 16, 17, 19, 25], [20], [11, 12]]
    result = [10, 11, 12, 12, 15, 16, 17, 19, 20, 20, 25]
else:
    arrays, result = generate(narrays, nvalues)


with open('input.txt', 'w') as f:
    print(len(arrays), file=f)
    print(*map(len, arrays), file=f)
    for array in arrays:
        print(*array, file=f)

with open('expected-output.txt', 'w') as f:
    STEP = 12
    for i in range(0, len(result), STEP):
        print(*result[i:i + STEP], file=f)
