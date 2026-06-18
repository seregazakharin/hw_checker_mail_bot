#!/usr/bin/env python3

import itertools
import sys

if len(sys.argv) < 3:
    print('same-values.py file1 file2', file=sys.stderr)
    exit(2)

def scanfile(f):
    for line in f:
        yield from line.split()

def add(balance, word, factor):
    if word is not None:
        word = word.lower()
        balance.setdefault(word, 0)
        balance[word] += factor
        if balance[word] == 0:
            del balance[word]

with open(sys.argv[1]) as f1:
    with open(sys.argv[2]) as f2:
        f1 = scanfile(f1)
        f2 = scanfile(f2)
        balance = {}
        for v1, v2 in itertools.zip_longest(f1, f2):
            add(balance, v1, -1)
            add(balance, v2, +1)
        if balance:
            for (word, count), _ in zip(balance.items(), range(100)):
                print('{:10}: {:+3}'.format(word, count))
            if len(balance) > 100:
                print('...')
            exit(1)
        else:
            exit(0)
