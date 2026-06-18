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

    moore1 = gen_moore(nstates1, nsyms1, nsyms2, ALPHABET)
    moore2 = gen_moore(nstates2, nsyms2, nsyms2)
    moore12 = compose(moore1, moore2)

    with open('input.txt', 'w') as f:
        print_moore(*moore1, f)
        print(file=f)
        print_moore(*moore2, f)

    with open('expected-output.txt', 'w') as f:
        print_moore(*moore12, f)

    if nstates1 * nsyms1 + nstates2 * nsyms2 + len(moore12[1]) * nsyms1 < 200:
        with open('comment.dot', 'w') as f:
            print('digraph {', file=f)
            print('    rankdir=LR', file=f)
            print_moore_dot(*moore1, 'a', f)
            print(file=f)
            print_moore_dot(*moore2, 'b', f)
            print(file=f)
            print_moore_dot(*moore12, 'ab', f)
            print('}', file=f)


def gen_moore(nstates, nsyms_in, nsyms_out, alphabet=None):
    q0, trans, outs = dmgraphs.gen_mealy(nstates, nsyms_in, nsyms_out, alphabet)
    outs = [outs_line[0] for outs_line in outs]
    return q0, trans, outs


def print_moore(q0, trans, outs, f):
    print(len(trans), len(trans[0]), q0, file=f)
    for line, out in zip(trans, outs):
        print(*line, out, file=f)


def print_moore_dot(q0, trans, outs, mark, f):
    print(f'    fictive{mark} [style=invis]', file=f)
    print(f'    fictive{mark} -> {mark}{q0}', file=f)
    for i, (trans_line, out) in enumerate(zip(trans, outs)):
        print(f'    {mark}{i} [label="{i}({out})"]', file=f)
        for ins, next_ in zip(ALPHABET, trans_line):
            print(f'    {mark}{i} -> {mark}{next_} [label = "{ins}"]', file=f)


def compose(moore1, moore2):
    q01, trans1, outs1 = moore1
    q02, trans2, outs2 = moore2
    number = {}
    trans12 = []
    outs12 = []

    def dfs(pair):
        q1, q2 = pair
        number[pair] = len(number)
        trans_line = []
        trans12.append(trans_line)
        y = ord(outs1[q1]) - ord('a')
        q2n = trans2[q2][y]
        z = outs2[q2]
        outs12.append(z)
        for q1n in trans1[q1]:
            pairn = (q1n, q2n)
            if pairn not in number:
                dfs(pairn)
            trans_line.append(number[pairn])

    dfs((q01, q02))
    return 0, trans12, outs12


if __name__ == '__main__':
    main()
