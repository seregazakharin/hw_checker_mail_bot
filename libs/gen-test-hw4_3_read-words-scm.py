#!/usr/bin/env python3

import random
import sys


VOWELS = 'aeiouy'
CONSONANTS = 'bcdfghjklmnpqrstvwxz'
GARBAGE = '!@#$%^&*()[]{};:\'",<.>/?'
MINLEN = 40
MAXLEN = 80
MAXLINES = 10


def words_line(edges):
    length = random.randint(MINLEN, MAXLEN)
    res = ''
    while len(res) < length:
        v = random.choice(VOWELS)
        c = random.choice(CONSONANTS)
        syllables = [c, v, c + v, v + c] + [' '] * 3
        res += random.choice(syllables)

    random3sp = lambda: random.choice((' ', '  ', '   '))

    if edges == '?':
        ledge = random.choice('stn')   # add spaces / trim spaces / none
        redge = random.choice('stn')
    else:
        ledge = edges
        redge = edges

    if ledge == 's':
        res = random3sp() + res
    elif ledge == 't':
        res = res.lstrip()

    if redge == 's':
        res += random3sp()
    elif redge == 't':
        res = res.rstrip()

    return res


def garbage_line(edges):
    length = random.randint(MINLEN, MAXLEN)
    res = ''
    while len(res) < length:
        v = random.choice(VOWELS)
        c = random.choice(CONSONANTS)
        g = random.choice(GARBAGE)
        syllables = [c, v, c + v, v + c, g] + [' '] * 3
        res += random.choice(syllables)

    return res


param = sys.argv[-1]
if param == 'task':
    source = ['  one two three   ', 'four five  six  ']
else:
    lines = random.randint(1, MAXLINES)

    edges = '?'
    if param == 'sp':
        random_line = lambda e: ' ' * random.randint(MINLEN, MAXLEN)
    elif param in 'stn':
        edges = param
        random_line = words_line
    elif param == 'g':
        random_line = garbage_line
    else:
        random_line = random.choice([words_line, garbage_line])

    source = [random_line(edges) for _ in range(lines)]

source = '\n'.join(source)


with open('input.txt', 'w') as f:
    print(source, file=f)


with open('comment.txt', 'w') as f:
    print('Пробелы заменены на точки:\n', file=f)
    print(source.replace(' ', '.'), file=f)


with open('expected-output.scm', 'w') as f:
    words = source.split()
    words = map(lambda w: w.replace('"', r'\"'), words)
    print('(define expected-output', file=f)
    print('  (list ', end='', file=f)
    print(*map(lambda w: f'"{w}"', words), sep='\n        ', end='', file=f)
    print('))', file=f)
