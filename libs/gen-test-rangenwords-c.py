#!/usr/bin/env python3

import random
import rangetools
import sys


MAXNUMBERS = 1000000
MAXOPS = 20000
ALPHABET = "abcdefghijklmnopqrstuvwxyz" + 10 * "_"


randletter = lambda: random.choice(ALPHABET)
randarray = lambda n: [randletter() for _ in range(n)]
randindex = lambda xs: random.randint(0, len(xs) - 1)
parsenum = (
    lambda val, max_: max_ if val == "max" else min(int(float(val)), max_)
)


def gen_exp_in_range(maxval):
    res = 0
    while not (1 <= res <= maxval):
        res = int(random.expovariate(1 / maxval**0.5))
    return res


def segtree_one(c):
    nospace = c != "_"
    return (nospace, int(nospace), nospace)


def segtree_op(left, right):
    ll, ln, lr = left
    rl, rn, rr = right
    n = ln + rn - int(lr and rl)
    return ll, n, rr


def segtree_value(state):
    _, nwords, _ = state
    return nwords


def main():
    param = sys.argv[-1]
    if param.count("/") == 1:
        nvals, nops = param.split("/")
        nvals = parsenum(nvals, MAXNUMBERS)
        nops = parsenum(nops, MAXOPS)
    else:
        nvals = gen_exp_in_range(MAXNUMBERS)
        nops = gen_exp_in_range(MAXOPS)

    array = randarray(nvals)
    ops = []
    ans = []

    segtree = rangetools.SegmentTree(map(segtree_one, array), segtree_op)

    for opno in range(nops):
        if random.choice("mu") == "m" or opno == nops - 1:
            l = randindex(array)
            r = randindex(array)
            if l > r:
                l, r = r, l
            ops.append(("COUNT", l, r))
            ans.append(segtree_value(segtree.query(l, r)))
        else:
            i = randindex(array)
            v = randletter()
            segtree.update(i, segtree_one(v))
            ops.append(("UPD", i, v))

    ops.append(("END",))

    with open("input.txt", "w") as f:
        print("".join(array), file=f)
        for op in ops:
            print(*op, file=f)

    with open("expected-output.txt", "w") as f:
        print(*ans, sep="\n", file=f)


if __name__ == "__main__":
    main()
