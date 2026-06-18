#!/usr/bin/env python3

import random
import string
import sys


WORD_SOURCE_LEN = 100
WORDS = None


def gen_word():
    global WORDS
    while not WORDS:
        alphabet = string.ascii_lowercase + ' '
        word_source = ''
        while len(word_source) < WORD_SOURCE_LEN:
            word_source += random.choice(alphabet)
        WORDS = word_source.split()

    return random.choice(WORDS)


params = sys.argv[-1]
if len(params) == 2:
    mode, size = params
else:
    mode, size = 'xx'


if mode == 'a':
    WORDS = 'a'
elif mode == 'z':
    WORDS = [string.ascii_lowercase]
else:
    # Слова сгенерируются случайно
    pass


if size == 'z':
    minlen, maxlen = 1, 1
elif size == 's':
    minlen, maxlen = 1, 100
elif size == 'm':
    minlen, maxlen = 100, 10000
elif size == 'b':
    minlen, maxlen = 10000, 10**6
elif size == '6':
    minlen, maxlen = 10**6, 10**6
else:
    minlen, maxlen = 1, 10**6


n = random.randint(minlen, maxlen)

total_len = 0
input_strings = []
while True:
    new_word = gen_word()
    input_strings.append(new_word)
    total_len += len(new_word)
    if total_len > n:
        break
input_string = ''.join(input_strings)[:n]

with open('input.txt', 'w') as f:
    print(input_string, file=f)

with open('expected-output.txt', 'w') as f:
    print(''.join(sorted(input_string)), file=f)
