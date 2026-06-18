#!/usr/bin/env python3

import dmgraphs
import random
import sys


MAX_STATES = 100000
MAX_INSYMBOLS = 50
MAX_OUTSYMBOLS = 50
MAX_TABLE = 1e6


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
    else:
        try:
            nstates, nins, nouts = map(int, map(float, param.split('/')))
            nstates = adjust_range(nstates, 1, MAX_STATES)
            nins = adjust_range(nins, 2, MAX_INSYMBOLS)
            nouts = adjust_range(nouts, 1, MAX_OUTSYMBOLS)
        except ValueError:
            while True:
                nstates = random.randint(1, MAX_STATES)
                nins = random.randint(2, MAX_INSYMBOLS)
                if nstates * nins <= MAX_TABLE:
                    break
            nouts = random.randint(1, MAX_OUTSYMBOLS)
        q0, trans_table, outs_table = dmgraphs.gen_mealy(nstates, nins, nouts)
    trans_table_c, outs_table_c = dmgraphs.canonic(q0, trans_table, outs_table)

    with open('input.txt', 'w') as f:
        dmgraphs.print_mealy_automata_as_input(q0, trans_table, outs_table, f)

    with open('expected-output.txt', 'w') as f:
        dmgraphs.print_mealy_automata_as_input(0, trans_table_c, outs_table_c, f)


if __name__ == '__main__':
    main()
