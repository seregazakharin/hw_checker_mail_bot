#!/usr/bin/env python3

import random
import rangetools
import sys


MAXNUMBERS = 1000000
MAXOPS = 20000


randchar = lambda: chr(random.randint(33, 126))
randarray = lambda n: [randchar() for _ in range(n)]
randindex = lambda xs: random.randint(0, len(xs) - 1)


def parsenum(val, max_):
    if val == "max":
        return max_
    else:
        return min(int(float(val)), max_)


def gen_exp_in_range(maxval):
    res = 0
    while not (1 <= res <= maxval):
        res = int(random.expovariate(1 / maxval**0.5))
    return res


def sieve():
    primes = []
    numbers = range(3, 2**15, 2)
    while len(numbers) > 0:
        prime = numbers[0]
        primes.append(prime)
        numbers = [num for num in numbers if num % prime != 0]
    return primes


def segtree_one(q, r):
    return lambda c: (ord(c) % r, q % r)


def segtree_op(r):
    def op(left, right):
        hs, qs = left
        ht, qt = right
        return (hs * qt + ht) % r, (qs * qt) % r

    return op


def segtree_value(state):
    hs, qs = state
    return hs


def main():
    param = sys.argv[-1]
    try:
        nvals, nops = param.split("/")
        nvals = parsenum(nvals, MAXNUMBERS)
        nops = parsenum(nops, MAXOPS)
    except Exception:
        nvals = gen_exp_in_range(MAXNUMBERS)
        nops = gen_exp_in_range(MAXOPS)

    primes = sieve()
    while True:
        Q = random.choice(primes)
        R = random.choice(primes)
        if Q != R:
            break

    array = randarray(nvals)
    ops = []
    ans = []

    segtree_one_qr = segtree_one(Q, R)
    segtree = rangetools.SegmentTree(map(segtree_one_qr, array), segtree_op(R))

    for opno in range(nops):
        if random.choice("mu") == "m" or opno == nops - 1:
            l = randindex(array)
            r = randindex(array)
            if l > r:
                l, r = r, l
            ops.append(("HASH", l, r))
            ans.append(segtree_value(segtree.query(l, r)))
        else:
            i = randindex(array)
            v = randchar()
            segtree.update(i, segtree_one_qr(v))
            ops.append(("UPD", i, v))

    ops.append(("END",))

    with open("input.txt", "w") as f:
        print(Q, R, file=f)
        print("".join(array), file=f)
        for op in ops:
            print(*op, file=f)

    with open("expected-output.txt", "w") as f:
        print(*ans, sep="\n", file=f)


if __name__ == "__main__":
    main()
