#!/usr/bin/env python3

import math
import random
import rangetools
import sys


MAXNUMBERS = 300*10**3
MAXVALABS = 10**9
MAXOPS = 10**6
SIGNS = (+1, -1)


randnum = lambda: random.randint(-MAXVALABS, +MAXVALABS)
parsenum = lambda val, max_: max_ if val=='max' else min(int(float(val)), max_)


def randindex(xs):
    maxbound = int(len(xs)**0.5) + 1
    bound = random.randint(1, maxbound)
    if bound == 1:
        return 0
    elif bound == maxbound:
        return len(xs) - 1
    else:
        return random.randrange(len(xs))
    


def gen_exp_in_range(maxval):
    res = 0
    while not (1 <= res <= maxval):
        res = int(random.expovariate(1/maxval**0.5))
    return res


def primes_sequence(limit):
    def gen_primes():
        numbers = range(3, limit + 1, 2)
        primes = [2]
        while primes[-1]**2 < limit:
            numbers = iter(numbers)
            prime = next(numbers, None)
            if not prime:
                return primes
            primes.append(prime)
            sieve = lambda s, p: (n for n in s if n % p != 0)
            numbers = sieve(numbers, prime)
        return primes + list(numbers)

    primes = gen_primes() + [1]

    # Мутабельный список необходим, т.к. без него переменная current
    # будет считаться локальной (а не захваченной) внутри next_val(),
    # что будет приводить к синтаксической ошибке.
    #
    # Поэтому захватываем переменную только для чтения с мутабельным
    # содержимым.
    current = [1]
    while current[0] < MAXVALABS**0.5:
        current[0] *= random.choice(primes)

    def next_val():
        grow = [current[0] * p for p in primes]
        grow = [g for g in grow if g <= MAXVALABS]
        grow = random.choice(grow)

        fall = [current[0] // p for p in primes if current[0] % p == 0]
        fall = random.choice(fall)

        mode = random.choice('++=--')
        if mode == '+':
            current[0] = grow
        elif mode == '-':
            current[0] = fall

        return random.choice(SIGNS) * current[0]

    return next_val


def fib_sequence():
    current = [1, 2]

    def forward():
        current[:] = [current[1], current[0] + current[1]]
    def backward():
        current[:] = [current[1] - current[0], current[0]]

    while current[0] <= MAXVALABS**0.5:
        forward()

    def next_val():
        mode = random.choice('++=--')
        if mode == '+':
            forward()
            if current[0] > MAXVALABS:
                backward()
        elif mode == '-':
            backward()
            if current[0] < -MAXVALABS:
                forward()

        return random.choice(SIGNS) * current[0]

    return next_val


def scaled_random():
    SCALE_MAX = 1000

    while True:
        scale = random.randint(-SCALE_MAX, SCALE_MAX)
        if scale != 0:
            break

    def next_val():
        return randnum() // SCALE_MAX * scale

    return next_val


param = sys.argv[-1]

if param.startswith('p'):
    generator = primes_sequence(100)
    param = param[1:]
elif param.startswith('f'):
    generator = fib_sequence()
    param = param[1:]
elif param.startswith('r'):
    generator = randnum
    param = param[1:]
elif param.startswith('s'):
    generator = scaled_random()
    param = param[1:]
else:
    generator = random.choice([primes_sequence(100), fib_sequence(), randnum,
                               scaled_random()])

if param.count('/') == 1:
    nvals, nops = param.split('/')
    nvals = parsenum(nvals, MAXNUMBERS)
    nops = parsenum(nops, MAXOPS)
else:
    nvals = gen_exp_in_range(MAXNUMBERS)
    nops = gen_exp_in_range(MAXOPS)

array = [generator() for _ in range(nvals)]
st = rangetools.SparseTable(array, math.gcd)
queries = []
answers = []
query_set = set()

for opno in range(nops):
    while True:
        l = randindex(array)
        r = randindex(array)
        if l > r:
            l, r = r, l
        if (l, r) not in query_set:
            break
    queries.append((l, r))
    query_set.add((l, r))
    if len(query_set) >= nvals * (nvals - 1) / 2:
        query_set = set()
    answers.append(st.query(l, r))


with open('input.txt', 'w') as f:
    print(len(array), file=f)
    print(*array, file=f)
    print(nops, file=f)
    for query in queries:
        print(*query, file=f)

with open('expected-output.txt', 'w') as f:
    print(*answers, sep='\n', file=f)
