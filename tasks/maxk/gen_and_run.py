#!/usr/bin/env python3

import random
import sys


if len(sys.argv) >= 1 and sys.argv[1] == 'big':
    MINPOW = 10
    MAXPOW = 20
elif len(sys.argv) >= 1 and sys.argv[1] == 'small':
    MINPOW = 1
    MAXPOW = 10
else:
    MINPOW = 3
    MAXPOW = 20


def gen():
    pown = random.randint(MINPOW, MAXPOW)
    powk = random.randint(MINPOW, pown)

    n = 1e7
    while n < 1 or 1e6 <= n:
        n = int(random.random() * 2**pown)

    k = 1e7
    while k == 0 or n < k:
        k = int(random.random() * 2**powk)

    array = [random.randint(-1e9, 1e9) for x in range(n)]

    cur_sum_k = sum(array[i] for i in range(k))
    max_sum_k = cur_sum_k

    for i in range(k, n):
        cur_sum_k = cur_sum_k + array[i] - array[i - k]
        max_sum_k = max(cur_sum_k, max_sum_k)
        if cur_sum_k <= -2**31 or 2**31 - 1 <= cur_sum_k:
            return False, None

    return True, n, array, k, max_sum_k

ok = False

while not ok:
    ok, *res = gen()

n, array, k, max_sum_k = res

with open('input.txt', 'w') as f:
    print(n, file=f)
    i = 0
    LINE=7
    while i < n:
        print(*array[i:i+LINE], file=f)
        i += LINE
    print(k, file=f)

with open('expected-output.txt', 'w') as f:
    print(max_sum_k, file=f)
