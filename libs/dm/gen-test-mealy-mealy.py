#!/usr/bin/env python3

import collections
import dmgraphs
import enum
import random
import sys


MAX_SYMS = 26
MAX_STATES = 20
ALPHABET = 'abcdefghijklmnopqrstuvwxyz'


def adjust_range(val, min_, max_):
    return min(max(min_, val), max_)


def main():
    param = sys.argv[-1]

    expect = False
    if '=' in param:
        param, expect = param.split('=')
        if expect != '@':
            expect_len = int(expect)
        else:
            expect_len = -1
        expect = True

    try:
        nstates1, nsyms1, nstates2, nsyms2 = \
            map(int, map(float, param.split('/')))
        nstates1 = adjust_range(nstates1, 1, MAX_STATES)
        nsyms1 = adjust_range(nsyms1, 1, MAX_SYMS)
        nstates2 = adjust_range(nstates2, 1, MAX_STATES)
        nsyms2 = adjust_range(nsyms2, 1, MAX_SYMS)
    except ValueError:
        nstates1 = random.randint(1, MAX_STATES)
        nsyms1 = random.randint(1, MAX_SYMS)
        nstates2 = random.randint(1, MAX_STATES)
        nsyms2 = random.randint(1, MAX_SYMS)

    mealy1 = dmgraphs.gen_mealy(nstates1, nsyms1, nsyms2, ALPHABET)
    mealy2 = dmgraphs.gen_mealy(nstates2, nsyms2, nsyms2)
    mealy12 = compose(mealy1, mealy2)

    with open('input.txt', 'w') as f:
        print_mealy(*mealy1, f)
        print()
        print_mealy(*mealy2, f)

    with open('expected-output.txt', 'w') as f:
        print_mealy(*mealy12, f)

    if nstates1 * nsyms1 + nstates2 * nsyms2 + len(mealy12[1]) * nsyms1 < 200:
        with open('comment.dot', 'w') as f:
            print('digraph {', file=f)
            print('    rankdir=LR', file=f)
            print_mealy_dot(*mealy1, 'a', f)
            print(file=f)
            print_mealy_dot(*mealy2, 'b', f)
            print(file=f)
            print_mealy_dot(*mealy12, 'ab', f)
            print('}', file=f)


def print_mealy(q0, trans, outs, f):
    print(len(trans), len(trans[0]), q0, file=f)
    for line in trans + outs:
        print(*line, file=f)


def print_mealy_dot(q0, trans, outs, mark, f):
    print(f'    fictive{mark} [style=invis]', file=f)
    print(f'    fictive{mark} -> {mark}{q0}', file=f)
    for i, (trans_line, outs_line) in enumerate(zip(trans, outs)):
        print(f'    {mark}{i} [label="{i}"]', file=f)
        for ins, next_, out in zip(ALPHABET, trans_line, outs_line):
            print(f'    {mark}{i} -> {mark}{next_} [label = "{ins}({out})"]', file=f)


def compose(mealy1, mealy2):
    q01, trans1, outs1 = mealy1
    q02, trans2, outs2 = mealy2
    number = {}
    trans12 = []
    outs12 = []

    def dfs(pair):
        q1, q2 = pair
        number[pair] = len(number)
        trans_line, outs_line = [], []
        trans12.append(trans_line)
        outs12.append(outs_line)
        for q1n, y in zip(trans1[q1], outs1[q1]):
            y = ord(y) - ord('a')
            q2n = trans2[q2][y]
            z = outs2[q2][y]
            pairn = (q1n, q2n)
            if pairn not in number:
                dfs(pairn)
            trans_line.append(number[pairn])
            outs_line.append(z)

    dfs((q01, q02))
    return 0, trans12, outs12



if __name__ == '__main__':
    main()
