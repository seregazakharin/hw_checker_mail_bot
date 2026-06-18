#!/usr/bin/env python3

import random
import sys


MAXFRACS = 1000000
MAXVAL = 1000000


class Frac:
    maxval = MAXVAL

    def __init__(self, *params):
        if params:
            self.num, self.denom = params
        else:
            self.num = random.randint(0, Frac.maxval)
            self.denom = random.randint(1, Frac.maxval)

    def val(self):
        return self.num / self.denom

    def __str__(self):
        return f'{self.num}/{self.denom}'


parsenum = lambda val, max: max if val=='max' else int(float(val))


def gen_exp_in_range(maxval):
    res = 0
    while not (1 <= res <= maxval):
        res = int(random.expovariate(1/maxval**0.5))
    return res


param = sys.argv[-1]

if param == 'test1':
    fracs = [Frac(94, 98), Frac(13, 99), Frac(38, 25), Frac(39, 43),
             Frac(43, 2), Frac(45, 89), Frac(87, 78), Frac(54, 74),
             Frac(81, 86), Frac(48, 13)]
    count = len(fracs)
else:
    if param.startswith('s'):
        Frac.maxval = 100
        param = param[1:]

    if param.isdigit():
        count = parsenum(param, MAXFRACS)
    else:
        count = gen_exp_in_range(MAXFRACS)

    fracs = [Frac() for _ in range(count)]

l, r, maxprod = 0, 0, fracs[0].val()
start, prod = 0, 1
i = 0
while i < count:
    while prod * fracs[i].val() > 1e10:
        fracs[i] = Frac()

    prod = prod * fracs[i].val()
    if prod > maxprod:
        maxprod = prod
        l = start
        r = i
    i += 1
    if prod < 1:
        prod = 1
        start = i

with open('input.txt', 'w') as f:
    print(count, file=f)
    print(*fracs, file=f)

with open('expected-output.txt', 'w') as f:
    print(l, r, file=f)

with open('comment.txt', 'w') as f:
    print('Maximal production is', maxprod, file=f)
