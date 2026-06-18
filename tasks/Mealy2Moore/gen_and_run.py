#!/usr/bin/env python3

import dmgraphs
import random
import sys
import time


MAX_STATES = 90
MAX_INSYMBOLS = 90
MAX_OUTSYMBOLS = 90


def adjust_range(val, min_, max_):
    return min(max(min_, val), max_)


def flat(xss):
    return (x for xs in xss for x in xs)


def main():
    param = sys.argv[-1]

    if param == 'task':
        in_symbols = ['00', '01', '10', '11']
        out_symbols = ['0', '1']
        trans_table = [[0, 0, 0, 1], [0, 1, 1, 1]]
        outs_table = [[0, 1, 1, 0], [1, 0, 0, 1]]
        nstates = len(trans_table)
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

        # В сгенерированном автомате все состояния прямо или косвенно
        # доступны из q0, так что все, кроме q0, являются непреходящими.
        # Обеспечиваем "непреходящесть" состояния q0.
        while nstates > 1:
            q = random.randrange(nstates)
            if q != q0:
                sym = random.randrange(nins)
                trans_table[q] = [q0 if j == sym else qold
                                  for j, qold in enumerate(trans_table[q])]
                break

        out_symbols = list(set(flat(outs_table)))
        random.shuffle(out_symbols)
        outs_table = [[out_symbols.index(sym) for sym in line]
                      for line in outs_table]

        in_symbols = dmgraphs.gen_alphabet(nins, exclude=out_symbols)

    moore_states = set(zip(flat(trans_table), flat(outs_table)))
    mstate_for_no = list(enumerate(sorted(moore_states)))
    no_for_mstate = { state : no for no, state in mstate_for_no }

    with open('input.txt', 'w') as f:
        print(len(in_symbols), file=f)
        print(*in_symbols, file=f)
        print(len(out_symbols), file=f)
        print(*out_symbols, file=f)
        print(nstates, file=f)
        for line in trans_table:
            print(*line, file=f)
        for line in outs_table:
            print(*line, file=f)

    with open('expected-output.txt', 'w') as f:
        print('digraph {', file=f)
        print('    rankdir = LR', file=f)
        for i, (q, y) in mstate_for_no:
            y = out_symbols[y]
            print('    {} [label = "({},{})"]'.format(i, q, y), file=f)
        for i, (q, y) in mstate_for_no:
            for j, sym in enumerate(in_symbols):
                n = no_for_mstate[(trans_table[q][j], outs_table[q][j])]
                print('    {} -> {} [label = "{}"]'.format(i, n, sym),
                      file=f)
        print('}', file=f)


if __name__ == '__main__':
    main()
