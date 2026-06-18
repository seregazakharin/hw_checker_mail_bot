#!/usr/bin/env python3

import dmgraphs
import random
import sys


MAX_STATES = 10000
MAX_INSYMBOLS = 26
MAX_OUTSYMBOLS = 50


def adjust_range(val, min_, max_):
    return min(max(min_, val), max_)


def main():
    param = sys.argv[-1]
    if param == 'task':
        q0 = 0
        trans_table = [[1, 3, 3],
                       [1, 1, 2],
                       [2, 2, 2],
                       [1, 2, 3]]
        outs_table = [['x', 'y', 'y'],
                      ['y', 'y', 'x'],
                      ['x', 'x', 'x'],
                      ['x', 'y', 'y']]
        nstates = len(trans_table)
        nins = len(trans_table[0])
    else:
        try:
            nstates, nins, nouts = map(int, map(float, param.split('/')))
            nstates = adjust_range(nstates, 1, MAX_STATES)
            nins = adjust_range(nins, 2, MAX_INSYMBOLS)
            nouts = adjust_range(nouts, 1, MAX_OUTSYMBOLS)
        except ValueError:
            nstates = random.randint(1, MAX_STATES)
            nins = random.randint(2, MAX_INSYMBOLS)
            nouts = random.randint(1, MAX_OUTSYMBOLS)
        q0, trans_table, outs_table = dmgraphs.gen_mealy(nstates, nins, nouts)

    with open('input.txt', 'w') as f:
        dmgraphs.print_mealy_automata_as_input(q0, trans_table, outs_table, f)

    with open('expected-output.txt', 'w') as f:
        print('digraph {', file=f)
        print('    rankdir = LR', file=f)
        for q in range(nstates):
            for col, let in zip(range(nins), 'abcdefghijklmnopqrstuvwxyz'):
                n = trans_table[q][col]
                out = outs_table[q][col]
                print('    {} -> {} [label = "{}({})"]'.format(q, n, let, out),
                      file=f)
        print('}', file=f)


if __name__ == '__main__':
    main()
