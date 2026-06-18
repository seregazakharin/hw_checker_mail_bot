#!/usr/bin/env python3

import random
import sys


COUNT = 8

if sys.argv[-1] in ('3', '5'):
    vals = (-1, 0, 1) if sys.argv[-1] == '5' else (-2, -1, 0, 1, 2)

    def gen_array():
        return [random.choice(vals) for _ in range(COUNT)]

    def prod(xs):
        res = 1
        for x in xs:
            res *= x
        return res


    while True:
        xs = gen_array()
        ys = gen_array()

        if sum(xs) == sum(ys) and prod(xs) == prod(ys) and sorted(xs) != sorted(ys):
            break

    with open('input.txt', 'w') as f:
        print(*xs, file=f)
        print(*ys, file=f)

    with open('expected-output.txt', 'w') as f:
        print('no', file=f)

    exit()

elif len(sys.argv) > 1 and sys.argv[1] == 'y-u':
    yes = True
    unique = True
elif len(sys.argv) > 1 and sys.argv[1] == 'y':
    yes = True
    unique = False
elif len(sys.argv) > 1 and sys.argv[1] == 'n-u':
    yes = False
    unique = True
elif len(sys.argv) > 1 and sys.argv[1] == 'n':
    yes = False
    unique = False
else:
    yes = random.choice((True, False))
    unique = random.choice((True, False))

randint = lambda: random.randint(-1000000, 1000000)

if unique:
    uniques = COUNT
else:
    uniques = random.randint(1, COUNT)

xs = []
while len(xs) < uniques:
    r = randint()
    if r not in xs:
        xs.append(r)
while len(xs) < COUNT:
    r = random.choice(xs[:uniques])
    xs.append(r)
random.shuffle(xs)

ys = xs[:]
if not yes:
    mode = random.choice('ab')
    neq_values = set(ys[1:]) - { ys[0] }
    if mode == 'a' or not neq_values:
        indices = random.sample(range(COUNT), random.randint(1, COUNT))
        for i in indices:
            r = ys[i]
            while r in xs:
                r = randint()
            ys[i] = r
    else:
        ys[0] = random.choice(tuple(neq_values))
random.shuffle(ys)

xsys = [xs, ys]
random.shuffle(xsys)
xs, ys = xsys

answer = 'yes' if yes else 'no'

with open('input.txt', 'w') as f:
    print(*xs, file=f)
    print(*ys, file=f)

with open('expected-output.txt', 'w') as f:
    print(answer, file=f)
