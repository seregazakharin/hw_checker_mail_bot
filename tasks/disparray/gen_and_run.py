#!/usr/bin/env python3

import collections
import random
import sys


MAX_OPS = 100 * 1000
MAX_INDICES = 10**9
MAXVALABS = 10**9 - 1
MAX_TABLE = 19927  # простое число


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


def gen_operations(nops):
    operations = []
    answers = []
    array = {}
    live_indices = []

    while len(operations) < nops:
        command = random.choice('ST')  # aSsign/aT
        exist = random.choice('NXX')  # New/eXist/Delete
        if command == 'S':
            if exist == 'X':
                if not live_indices:
                    continue
                index = random.choice(live_indices)
            else:
                index = random.randrange(MAX_INDICES)

            if random.choice('SSSD') == 'S':  # Set/Delete
                value = random.randint(-MAXVALABS, +MAXVALABS)
                live_indices.append(index)
            else:
                value = 0

            array[index] = value
            operations.append(('ASSIGN', index, value))
        else:
            if exist == 'X':
                if not live_indices:
                    continue
                index = random.choice(live_indices)
            else:
                index = random.randrange(MAX_INDICES)

            value = array.get(index, 0)
            operations.append(('AT', index))
            answers.append(value)

    operations.append(('END',))
    return operations, answers


param = sys.argv[-1]
if param.count('/') == 1:
    nops, table_size = param.split('/')
    nops = parsenum(nops, MAX_OPS)
    table_size = parsenum(table_size, MAX_TABLE)
else:
    nops = gen_exp_in_range(MAX_OPS)
    table_size = gen_exp_in_range(MAX_TABLE)

operations, answers = gen_operations(nops)

with open('input.txt', 'w') as f:
    print(table_size, file=f)
    for op in operations:
        print(*op, file=f)

with open('expected-output.txt', 'w') as f:
    print(*answers, sep='\n', file=f)
