#!/usr/bin/env python3

import collections
import random
import sys


MAX_COUNT = 100 * 1000
MIN_VALUE = -2**31
MAX_VALUE = +2**31 - 1
MASK32 = (1 << 32) - 1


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


def zeroxor(xs):
    xormap = {}
    curxor = 0
    total = 0

    for x in xs:
        curxor ^= x
        curxor &= MASK32
        cur_count = xormap.get(curxor, 0)
        total += abs(curxor == 0) + cur_count
        xormap[curxor] = cur_count + 1

    return total


def zeroxor_naive(xs, fout):
    total = 0
    for i in range(0, len(xs)):
        for j in range(i, len(xs)):
            xor = 0
            slice_ = xs[i:j+1]
            for x in slice_:
                xor ^= x
            xor &= MASK32
            if xor == 0:
                total += 1
                slice_ = ', '.join(map(str, slice_))
                print(f'a[{i} : {j}] = {slice_}', file=f)
    return total


randval = lambda: random.randint(MIN_VALUE, MAX_VALUE)


def gen_random(count):
    return [randval() for _ in range(count)]


def gen_const(count):
    const = randval()
    return [const for _ in range(count)]


def gen_task(count):
    return [0, 14, 14, 2, 2, 0]


def gen_interest(count):
    xs = [None] * count
    xormap = {}
    xorvalues = []
    curxor = 0

    for i in range(count):
        case = random.choice('nnnnzxxxx')  # new/zero/exist 
        if xorvalues and case == 'x':
            x = random.choice(xorvalues)
        elif case == 'z':
            x = curxor
        else:
            x = randval()

        xs[i] = x
        curxor ^= x

        if curxor in xormap:
            xormap[curxor] += 1
        else:
            xormap[curxor] = 1
            xorvalues.append(as_signed(curxor))

    return xs


def as_signed(x):
    x = x & MASK32
    if x > (1 << 31):
        return x - (1 << 32)
    else:
        return x


param = sys.argv[-1]

if param == 'task':
    param = '6'
    gen_values = gen_task
elif param.startswith('r'):
    param = param[1:]
    gen_values = gen_random
elif param.startswith('c'):
    param = param[1:]
    gen_values = gen_const
elif param.startswith('i'):
    param = param[1:]
    gen_values = gen_interest
else:
    gen_values = random.choice([gen_random, gen_const])

count = parsenum(param, MAX_COUNT)
values = gen_values(count)
result = zeroxor(values)

with open('input.txt', 'w') as f:
    print(len(values), file=f)
    print(*values, file=f)

with open('expected-output.txt', 'w') as f:
    print(result, file=f)

if count <= 50:
    with open('comment.txt', 'w') as f:
        naive = zeroxor_naive(values, f)
        assert naive == result
