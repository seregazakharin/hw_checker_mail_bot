#!/usr/bin/env python3

import kmp
import random
import sys


def periodic_prefixes(pi):
    pepre = []
    for n, p in enumerate(pi):
        n += 1
        d = n - p
        if p > 0 and n % d == 0:
            pepre.append((n, n // d))
    return pepre


param = sys.argv[-1]
if param == 'task':
    input_string = 'aabaabaabaab'
    prefix_lens = [(2, 2), (6, 2), (9, 3), (12, 4)]
elif param.startswith('aa'):
    param = param[2:]
    if param.isdigit():
        length = int(param)
    else:
        length = int(1.5**random.randint(1, 17))

    input_string = 'a' * length
    prefix_lens = [(n + 1, n + 1) for n in range(1, length)]
elif param.startswith('aba'):
    param = param[3:]
    if param.isdigit():
        power = int(param)
    else:
        power = random.randint(1, 7)

    input_string = kmp.aba(power)
    prefix_lens = []
else: 
    if param.isdigit():
        n = int(param)
    else:
        n = random.randint(1, 100)

    while True:
        input_string, pi, _ = kmp.gen_kmp_needle(kmp.gen_alphabet(), n)
        prefix_lens = periodic_prefixes(pi)
        interest = list(filter(lambda xy: xy[0] != xy[1], prefix_lens))
        if n < 4 or len(interest) + 1 > len(input_string) ** 0.25:
            break

with open('input-args.txt', 'w') as f:
    print(input_string, file=f)

with open('expected-output.txt', 'w') as f:
    for x, y in prefix_lens:
        print(x, y, file=f)
