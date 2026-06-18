#!/usr/bin/env python3

import random
import rangetools
import sys


MAXNUMBERS = 1000000
MINVAL = -10**9
MAXVAL = +10**9
MAXOPS = 20000


class Sequence:
    minval = MINVAL
    maxval = MAXVAL

    @staticmethod
    def randnumber():
        return random.randint(Sequence.minval, Sequence.maxval)

    def __init__(self, count):
        self.array = [Sequence.randnumber() for _ in range(count)]

    def peak(self, pos):
        return abs(self[pos] >= self[pos - 1] and self[pos] >= self[pos + 1])

    def peaks(self, i = None, j = None):
        if i == None:
            i = 0
        if j == None:
            j = len(self) - 1
        return (self.peak(pos) for pos in range(i, j + 1))

    def __len__(self):
        return len(self.array)

    def __getitem__(self, pos):
        if 0 <= pos < len(self):
            return self.array[pos]
        elif pos < 0:
            return self.array[0]
        else:
            return self.array[-1]

    def __setitem__(self, pos, val):
        assert 0 <= pos < len(self)
        self.array[pos] = val

    def randindex(self):
        maxbound = int(len(self)**0.5)
        bound = random.randint(1, maxbound)
        if bound == 1:
            return 0
        elif bound == maxbound:
            return len(self) - 1
        else:
            return random.randrange(len(self))


parsenum = lambda val, max_: max_ if val=='max' else min(int(float(val)), max_)


def gen_exp_in_range(maxval):
    res = 0
    while not (1 <= res <= maxval):
        res = int(random.expovariate(1/maxval**0.5))
    return res


param = sys.argv[-1]

if param.startswith('s'):
    Sequence.minval = -1000
    Sequence.maxval = +1000
    param = param[1:]

if param.count('/') == 1:
    nvals, nops = param.split('/')
    nvals = parsenum(nvals, MAXNUMBERS)
    nops = parsenum(nops, MAXOPS)
else:
    nvals = gen_exp_in_range(MAXNUMBERS)
    nops = gen_exp_in_range(MAXOPS)

seq = Sequence(nvals)
source = list(seq.array)
ft = rangetools.FenwickTree(seq.peaks(), 0,
                            lambda x, y: x + y, lambda x, y: x - y)

operations = []
answers = []

for opno in range(nops):
    if random.choice('qu') == 'q' or opno == nops - 1:
        l = seq.randindex()
        r = seq.randindex()
        if l > r:
            l, r = r, l
        query = ft.query(l, r)
        operations.append(('PEAK', l, r))
        answers.append(query)
    else:
        i = seq.randindex()
        v = seq.randnumber()

        # previous, current, next
        pp, pc, pn = seq.peaks(i - 1, i + 1)
        seq[i] = v
        np, nc, nn = seq.peaks(i - 1, i + 1)
        if i > 0:
            ft.update(i - 1, np - pp)
        ft.update(i, nc - pc)
        if i < len(seq) - 1:
            ft.update(i + 1, nn - pn)
        operations.append(('UPD', i, v))

operations.append(('END',))


with open('input.txt', 'w') as f:
    print(len(seq), file=f)
    print(*source, file=f)
    for op in operations:
        print(*op, file=f)

with open('expected-output.txt', 'w') as f:
    print(*answers, sep='\n', file=f)
