#!/usr/bin/env python3

import random
import sys


gen_set = lambda: set(random.sample(range(32), random.randint(0, 31)))
universe = set(range(32))


if len(sys.argv) >= 2 and sys.argv[1] == 'zAB':
    set_a = set()
    set_b = set()
elif len(sys.argv) >= 2 and sys.argv[1] == 'zA':
    set_a = set()
    set_b = gen_set()
elif len(sys.argv) >= 2 and sys.argv[1] == 'zB':
    set_a = gen_set()
    set_b = set()
elif len(sys.argv) >= 2 and sys.argv[1] == 'uAB':
    set_a = universe
    set_b = universe
elif len(sys.argv) >= 2 and sys.argv[1] == 'uA':
    set_a = universe
    set_b = gen_set()
elif len(sys.argv) >= 2 and sys.argv[1] == 'uB':
    set_a = gen_set()
    set_b = universe
else:
    set_a = gen_set()
    set_b = gen_set()


with open('input.txt', 'w') as f:
    print(len(set_a), *set_a, file=f)
    print(len(set_b), *set_b, file=f)

with open('expected-output.txt', 'w') as f:
    print(*sorted(set_a & set_b), file=f)
