#!/usr/bin/env python3

import dmgraphs
import random
import sys


MAX_STATES = 50
MAX_WORD_LEN = 15
WORDS_PER_LINE = 8


def adjust_range(val, min_, max_):
    return min(max(min_, val), max_)


def main():
    param = sys.argv[-1]

    while True:
        if param == 'task':
            automata = (0,
                        [[0, 1], [0, 2], [1, 3], [3, 3]],
                        ['-x', '-y', '-x', 'yz'])
            word_len = 4
        elif param == 'task2':
            automata = (3,
                       [[0, 2], [1, 1], [0, 1], [4, 0], [2, 1]],
                       ['zx', 'z-', 'yy', '--', 'z-'])
            word_len = 5
        else:
            try:
                nstates, word_len = map(int, map(float, param.split('/')))
                nstates = adjust_range(nstates, 1, MAX_STATES)
                word_len = adjust_range(word_len, 1, MAX_WORD_LEN)
            except ValueError:
                nstates = random.randint(1, MAX_STATES)
                word_len = random.randint(2, MAX_WORD_LEN)

            automata = gen_automata(nstates)

        try:
            words = gen_lang_mealy(automata, word_len)
            break
        except TooMuchError:
            continue

    with open('input.txt', 'w') as f:
        q0, trans_table, outs_table = automata
        print(len(trans_table), file=f)
        print(file=f)
        for table in trans_table, outs_table:
            for line in table:
                print(*line, file=f)
            print(file=f)
        print(q0, file=f)
        print(word_len, file=f)

    with open('expected-output.txt', 'w') as f:
        words = sorted(word.decode() for word in words)
        for i in range(0, len(words), WORDS_PER_LINE):
            print(*words[i:i + WORDS_PER_LINE], file=f)


class TooMuchError(Exception):
    pass


def gen_automata(nstates):
    q0, trans_table, outs_table = dmgraphs.gen_mealy(nstates, 2, 4)
    symbols = sorted({sym for line in outs_table for sym in line})
    sym_map = dict(zip(symbols, 'xyz-'))
    outs_table = [[sym_map[sym] for sym in line]
                  for line in outs_table]
    return q0, trans_table, outs_table


def gen_lang_mealy(automata, word_len):
    q0, trans_table, outs_table = automata

    lambda_closure = []
    for q in range(len(trans_table)):
        result = set()
        unscanned = {q}
        while unscanned:
            q = unscanned.pop()
            result.add(q)
            unscanned |= {n for n, sym in zip(trans_table[q], outs_table[q])
                          if sym == '-' and n not in result}
        lambda_closure.append(result)

    targets = [[(nq, sym.encode())
                for lq in lc
                for nq, sym in zip(trans_table[lq], outs_table[lq])
                if sym != '-']
               for lc in lambda_closure]

    interned = {}
    wave = [(b'', q0)]
    for w in range(word_len):
        new_wave = []
        for word, q in wave:
            for nq, sym in targets[q]:
                new_word = bytes(word + sym)
                new_word = interned.setdefault(new_word, new_word)
                new_wave.append((new_word, nq))

            if len(interned) * word_len >= 24e6:
                print('try', w, len(interned), word_len, len(interned) * word_len)
                raise TooMuchError()

        wave = unique(new_wave)

    return interned.keys()


def unique(items):
    items.sort()
    write_pos, prev = 0, object()
    for item in items:
        if item != prev:
            items[write_pos] = item
            write_pos += 1
        prev = item

    del items[write_pos:]
    return items


if __name__ == '__main__':
    while True:
        try:
            main()
            break
        except MemoryError:
            print('Mem!')
