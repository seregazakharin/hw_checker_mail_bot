#!/usr/bin/env python3

import random
import sys


PRINTABLE=''.join(map(chr, range(33, 127)))


def key(line):
    return line.count('a')


def gen_random_lines(nlines):
    maxlen = max(nlines, 100)
    lines = {}
    line_chars = PRINTABLE

    while len(lines) < nlines:
        length = random.randint(1, maxlen)
        random_symbol = lambda _: random.choice(line_chars)
        line = ''.join(map(random_symbol, range(length)))
        if key(line) not in lines:
            lines[key(line)] = line
        line_chars += 'a'

    lines = list(lines.values())
    random.shuffle(lines)
    return lines

param = sys.argv[-1]
if '/' in param:
    nlines, doubles = param.split('/')
else:
    nlines = param
    doubles = '0'

if nlines.isdigit():
    nlines = int(nlines)
else:
    nlines = random.randint(1, 100)

lines = gen_random_lines(nlines)

if doubles.isdigit():
    doubles = int(doubles)
else:
    doubles = random.randint(0, nlines // 10)

while doubles:
    index = lambda: random.randint(0, nlines - 1)
    lines[index()] = lines[index()]
    doubles -= 1

with open('input.txt', 'w') as f:
    print(len(lines), file=f)
    print(*lines, sep='\n', file=f)

with open('expected-output.txt', 'w') as f:
    with open('comment.txt', 'w') as c:
        for line in sorted(lines, key=key):
            print(line, file=f)
            print('a × {}: {}'.format(key(line), line), file=c)
