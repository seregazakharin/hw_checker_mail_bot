#!/usr/bin/env python3

import random
import sys


def genmatrix():
    M = random.randint(1, 10)
    N = random.randint(1, 10)

    items = set()
    while len(items) < M * N:
        new = random.randint(-1000, 1000)
        items.add(new)

    items = iter(items)

    matrix = [[next(items) for j in range(N)] for i in range(M)]
    
    return M, N, matrix


def gentask():
    M, N, m = genmatrix()
    maxi = list(map(max, m))
    mt = list(map(lambda *xs: xs, *m))
    minj = list(map(min, mt))

    def saddlepoints():
        for i in range(M):
            for j in range(N):
                if m[i][j] == maxi[i] == minj[j]:
                    yield (i, j)
        yield None

    return M, N, m, next(saddlepoints())


if sys.argv[-1] == '42':
    M, N, m, sp = 1, 1, [[42]], (0, 0)
elif sys.argv[-1] == 'none':
    sp = 1
    while sp:
        M, N, m, sp = gentask()
elif sys.argv[-1] == 'one':
    sp = None
    while not sp:
        M, N, m, sp = gentask()
elif sys.argv[-1] == 'one+':
    M, N, sp = 1, 1, None
    while M < 4 or N < 4 or not sp:
        M, N, m, sp = gentask()
elif sys.argv[-1] == 'onebig':
    M, N, sp = 1, 1, None
    while M < 7 or N < 7 or not sp:
        M, N, m, sp = gentask()
elif sys.argv[-1] == 'col':
    N = 2
    while N != 1:
        M, N, m, sp = gentask()
elif sys.argv[-1] == 'row':
    M = 2
    while M != 1:
        M, N, m, sp = gentask()
else:
    M, N, m, sp = gentask()


with open('input.txt', 'w') as f:
    print(M, N, file=f)
    for line in m:
        print(*map("{:4}".format, line), file=f)

with open('expected-output.txt', 'w') as f:
    if sp:
        print(*sp, file=f)
    else:
        print('none', file=f)
