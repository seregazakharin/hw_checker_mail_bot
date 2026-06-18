#!/usr/bin/env python3

import random
import sys
import time


def gen_random_numbers(n):
    return [random.randint(-10**6, +10**6) for _ in range(n)]


def comb_enum(numbers, masks, base = 0, bits = ''):
    n = len(numbers)
    SPLIT = 7
    if n > SPLIT:
        nbase = numbers[:SPLIT]
        nrest = numbers[SPLIT:]
        lenbase = len(nbase)
        for mask in range(2**len(nbase)):
            sum = base
            smask = bits
            for num in nbase:
                sum += num * (mask & 1)
                smask += ('1' if mask & 1 else '0')
                mask >>= 1
            comb_enum(nrest, masks, sum, smask)
    else:
        for mask in range(2**len(numbers)):
            mask2 = mask
            sum = base
            for num in numbers:
                sum += num * (mask & 1)
                mask >>= 1
            if sum > 0 and (sum & (sum - 1)) == 0:
                smask = bits
                for num in numbers:
                    smask += ('1' if mask2 & 1 else '0')
                    mask2 >>= 1
                masks.append(smask)


if len(sys.argv) >= 2 and sys.argv[1].isdigit():
    count = int(sys.argv[1])
    count = min(max(1, count), 24)
else:
    count = random.randint(1, 24)

numbers = gen_random_numbers(count)
masks = []
start = time.time()
comb_enum(numbers, masks)
total = time.time() - start
print(f'{total:.2f} seconds')

with open('input.txt', 'w') as f:
    print(count, *numbers, file=f)

with open('expected-output.txt', 'w') as f:
    print(len(masks), file=f)

with open('comment.txt', 'w') as f:
    print(*numbers, file=f)
    if masks:
        for mask in masks:
            sel = [n for n, m in zip(numbers, mask) if m == '1']
            print(mask, *sel, '=', sum(sel), file=f)
    else:
        print('No combinations with required sums', file=f)
