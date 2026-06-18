#!/usr/bin/env python3

import itertools
import sys

if len(sys.argv) < 3:
    print('same-values.py file1 file2', file=sys.stderr)
    exit(2)

def scanfile(f):
    for line in f:
        yield from line.split()

with open(sys.argv[1], errors='ignore') as f1:
    with open(sys.argv[2], errors='ignore') as f2:
        f1 = scanfile(f1)
        f2 = scanfile(f2)
        for v1, v2 in itertools.zip_longest(f1, f2):
            if v1 == None or v2 == None or v1.lower() != v2.lower():
                exit(1)
        else:
            exit(0)
