#!/usr/bin/env python3

import random
import rangetools
import sys


MAXLENGTH = 1000000
MAXOPS = 10000
ALPHABET = 'abcdefghijklmnopqrstuvwxyz'
VOWELS = 'aeiouy'
CONSONANTS = 'bcdfghjklmnpqrstvwxz'


def random_word(length):
    result = []
    result_len = 0
    while result_len < length:
        v = random.choice(VOWELS)
        c = random.choice(CONSONANTS)
        syllable = random.choice([v, c, v + c, c + v])
        result.append(syllable)
        result_len += len(syllable)
    return ''.join(result)[:length]


randindex = lambda xs: random.randint(0, len(xs) - 1)
parsenum = lambda val, max_: max_ if val=='max' else min(int(float(val)), max_)


def gen_exp_in_range(maxval):
    res = 0
    while not (1 <= res <= maxval):
        res = int(random.expovariate(1/maxval**0.5))
    return res


param = sys.argv[-1]

if param.count('/') == 1:
    nvals, nops = param.split('/')
    nvals = parsenum(nvals, MAXLENGTH)
    nops = parsenum(nops, MAXOPS)
else:
    nvals = gen_exp_in_range(MAXLENGTH)
    nops = gen_exp_in_range(MAXOPS)


metric = lambda char: 1 << ALPHABET.index(char)


line = random_word(nvals)
operations = []
answers = []
tree = rangetools.SegmentTree(map(metric, line), lambda x, y: x ^ y)


def gen_query(small):
    l = randindex(line)
    if small:
        r = random.randint(l, l + 50)
        r = min(r, len(line) - 1)
    else:
        r = randindex(line)
        if l > r:
            l, r = r, l
    query = tree.query(l, r)
    if query == 0 or (query & (query - 1)) == 0:
        ans = 'YES'
    else:
        ans = 'NO'
    return l, r, ans

for opno in range(nops):
    mode = random.choice('Hhuu')
    if mode == 'H':
        for _ in range(100):
            l, r, ans = gen_query(True)
            if ans == 'YES' and r > l:
                break
        operations.append(('HD', l, r))
        answers.append(ans)
    elif random.choice('hu') == 'h' or opno == nops - 1:
        l, r, ans = gen_query(False)
        operations.append(('HD', l, r))
        answers.append(ans)
    else:
        i = randindex(line)
        length = min(len(line) - i, gen_exp_in_range(int(len(line)**0.5)))
        s = random_word(length)
        for j, c in enumerate(s):
            tree.update(i + j, metric(c))
        operations.append(('UPD', i, s))

operations.append(('END',))


with open('input.txt', 'w') as f:
    print(line, file=f)
    for op in operations:
        print(*op, file=f)

with open('expected-output.txt', 'w') as f:
    print(*answers, sep='\n', file=f)
