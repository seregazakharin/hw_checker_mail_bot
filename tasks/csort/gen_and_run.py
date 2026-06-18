#!/usr/bin/env python3

import random
import sys


VOWELS = 'aeiouy'
CONSONANTS = 'bcdfghjklmnpqrstvwxz'
MAXLINE = 99


def gen_word():
    syllables = random.randint(1, 5)
    result = ''
    for _ in range(syllables):
        syllable = [random.choice(VOWELS),
                    random.choice(CONSONANTS),
                    random.choice(VOWELS) + random.choice(CONSONANTS),
                    random.choice(CONSONANTS) + random.choice(VOWELS)]
        result += random.choice(syllable)
    return result


def gen_line(nwords):
    words = []
    while len(words) <= 2 * nwords - 1 and len(''.join(words)) <= MAXLINE:
        if (words):
            words.append(' ' * random.randint(1, 5))
        words.append(gen_word())
    words = words[:-2]
    return ''.join(words)


if sys.argv[-1].isdigit():
    nwords = int(sys.argv[-1])
else:
    nwords = random.randint(1, 30)


if sys.argv[-1] == 'task':
    line = 'qqq  www  t  aa rrr  bb  x y zz'
else:
    line = gen_line(nwords)

with open('input.txt', 'w') as f:
    print(line, file=f)

with open('expected-output.txt', 'w') as f:
    print(*sorted(line.split(), key=len), file=f)
