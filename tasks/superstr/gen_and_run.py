#!/usr/bin/env python3

import random
import sys

VOWELS = 'aeiouy'
CONSONANTS = 'bcdfghjklmnpqrstvwxz'


def gen_words(n):
    syllables = gen_syllables(n)
    chunks = syllables + [' ']*n
    words = []
    while len(words) != n:
        words = ''.join(random.choice(chunks) for i in range(4 * n)).split()
        words = not_included_word_set(words)
        words = sonority(words)
    return words


def gen_syllables(n):
    syllables = 2 * (list(VOWELS) + list(CONSONANTS))
    for c in CONSONANTS:
        for v in VOWELS:
            syllables.append(c + v)
            syllables.append(v + c)
    random.shuffle(syllables)
    return syllables[:2 * n]


def not_included_word_set(words):
    words = set(words)
    result = []
    proper_in = lambda s, t: s != t and s in t
    for word in words:
        if any(proper_in(word, other) for other in result):
            continue
        if any(proper_in(other, word) for other in result):
            continue
        result.append(word)
    return result


def sonority(words):
    has_vovel = lambda word: any((letter in VOWELS) for letter in word)
    accepted = lambda word: len(word) == 1 or has_vovel(word)
    return list(filter(accepted, words))


def superstring(words):
    alphabet = ''.join(sorted(set(''.join(words))))
    start_state = tuple((word, 0) for word in words)
    cur_states = { start_state : '' }
    known_states = dict(cur_states)

    while () not in cur_states:
        new_states = {}
        for word_states, path in cur_states.items():
            for symbol in alphabet:
                new_word_states = []
                for word_state in word_states:
                    new_word_states += word_advance(word_state, symbol)
                new_word_states = tuple(new_word_states)

                if new_word_states in known_states:
                    continue

                if new_word_states not in new_states:
                    new_states[new_word_states] = path + symbol
        known_states.update(cur_states)
        cur_states = new_states

    return cur_states[()]


def word_advance(word_state, symbol):
    word, *pos = word_state
    new_pos = [0]
    for p in pos:
        if word[p] == symbol:
            new_pos.append(p + 1)
    if new_pos[-1] == len(word):
        return []
    else:
        return [(word, *new_pos)]


option = sys.argv[-1]

if option[0] in '=/':
    eq = option[0]
    option = option[1:]
else:
    eq = random.choice('=/')

try:
    count = int(option)
except ValueError:
    print('wtf', option)
    count = random.randint(1, 10)

if count > 7:
    eq = '/'
elif count == 1:
    eq = '='

while True:
    words = gen_words(count)
    concat = ''.join(words)
    sup = superstring(words)
    if (len(concat) == len(sup)) == (eq == '='):
        break

with open('input.txt', 'w') as f:
    print(len(words), *words, sep='\n', file=f)

with open('expected-output.txt', 'w') as f:
    print(len(sup), file=f)

with open('comment.txt', 'w') as f:
    print('Some superstring is', sup, file=f)
