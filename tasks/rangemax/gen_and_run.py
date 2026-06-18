#!/usr/bin/env python3

import random
import rangetools
import sys


MAXNUMBERS = 1000000
MINVAL = -10**9
MAXVAL = +10**9
MAXOPS = 20000


randnum = lambda: random.randint(MINVAL, MAXVAL)
randarray = lambda n: [randnum() for _ in range(n)]
randindex = lambda xs: random.randint(0, len(xs) - 1)
parsenum = lambda val, max_: max_ if val=='max' else min(int(float(val)), max_)


def gen_exp_in_range(maxval):
    res = 0
    while not (1 <= res <= maxval):
        res = int(random.expovariate(1/maxval**0.5))
    return res


param = sys.argv[-1]

if param.count('/') == 1:
    nvals, nops = param.split('/')
    nvals = parsenum(nvals, MAXNUMBERS)
    nops = parsenum(nops, MAXOPS)
else:
    nvals = gen_exp_in_range(MAXNUMBERS)
    nops = gen_exp_in_range(MAXOPS)

array = randarray(nvals)
ops = []
ans = []
segtree = rangetools.SegmentTree(array, max)


for opno in range(nops):
    if random.choice('mu') == 'm' or opno == nops - 1:
        l = randindex(array)
        r = randindex(array)
        if l > r:
            l, r = r, l
        ops.append(('MAX', l, r))
        ans.append(segtree.query(l, r))
    else:
        i = randindex(array)
        v = randnum()
        segtree.update(i, v)
        ops.append(('UPD', i, v))

ops.append(('END',))


with open('input.txt', 'w') as f:
    print(nvals, file=f)
    print(*array, file=f)
    for op in ops:
        print(*op, file=f)

with open('expected-output.txt', 'w') as f:
    print(*ans, sep='\n', file=f)
