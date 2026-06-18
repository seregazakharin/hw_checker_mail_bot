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
        nstates_m, nsyms_m, nstates_r, nsyms_r = \
            map(int, map(float, param.split('/')))
        nstates_m = adjust_range(nstates_m, 1, MAX_STATES)
        nsyms_m = adjust_range(nsyms_m, 1, MAX_SYMS)
        nstates_r = adjust_range(nstates_r, 1, MAX_STATES)
        nsyms_r = adjust_range(nsyms_r, 1, MAX_SYMS)
    except ValueError:
        nstates_m = random.randint(1, MAX_STATES)
        nsyms_m = random.randint(1, MAX_SYMS)
        nstates_r = random.randint(1, MAX_STATES)
        nsyms_r = random.randint(1, MAX_SYMS)

    for _ in range(100):
        mealy = dmgraphs.gen_mealy(nstates_m, nsyms_m, nsyms_r, ALPHABET)
        q0_m, trans_m, outs_m = mealy
        dfa = gen_dfa(nstates_r, nsyms_r)
        q0_r, states_r = dfa
        ok, value = find_min_word(mealy, dfa)
        if ok:
            qms, sm, qrs, sr = value
            result_len = len(sr)
        else:
            result_len = -1

        if not expect or result_len == expect_len:
            break

    with open('input.txt', 'w') as f:
        print(nstates_m, nsyms_m, q0_m, file=f)
        for line in trans_m + outs_m:
            print(*line, file=f)
        print()
        print(nstates_r, nsyms_r, q0_r, file=f)
        for final, *trans in states_r:
            print('-+'[final], *trans, file=f)

    with open('expected-output.txt', 'w') as f:
        if ok:
            print(len(sr), file=f)
        else:
            print('none', file=f)

    if ok:
        with open('comment.txt', 'w') as f:
            print('Строка на входе автомата Мили:', repr(sm), file=f)
            print('Состояния автомата автомата Мили:', *qms, file=f)
            print('Строка на входе распознающего автомата:', repr(sr), file=f)
            print('Состояния автомата распознающего автомата:', *qrs, file=f)

    if nstates_m + nstates_r < 20:
        with open('comment.dot', 'w') as f:
            print('digraph {', file=f)
            print('    rankdir=LR', file=f)
            print('    fictivem [style=invis]', file=f)
            print(f'    fictivem -> m{q0_m}', file=f)
            for i, (trans_line, outs_line) in enumerate(zip(trans_m, outs_m)):
                for ins, next_, out in zip(ALPHABET, trans_line, outs_line):
                    print(f'    m{i} -> m{next_} [label = "{ins}({out})"]', file=f)
            print()
            print('    fictiver [style=invis]', file=f)
            print(f'    fictiver -> r{q0_r}', file=f)
            for i, (final, *nexts) in enumerate(states_r):
                shape = 'doublecircle' if final else 'circle'
                print(f'    r{i} [shape={shape}]', file=f)
                for sym, next_ in zip(ALPHABET, nexts):
                    print(f'    r{i} -> r{next_} [label="{sym}"]', file=f)
            print('}', file=f)


def gen_dfa(nstates, nsyms):
    q0, states, trans = dmgraphs.gen_mealy(nstates, nsyms, 2, '+-')
    return q0, [[tran[0] == '+'] + state for state, tran in zip(states, trans)]


def find_min_word(mealy, dfa):
    q0_m, trans_m, outs_m = mealy
    q0_r, states_r = dfa

    queue, i = [(q0_m, q0_r)], 0
    visited = {(q0_m, q0_r): ([q0_m], '', [q0_r], '')}

    while i < len(queue):
        qm, qr = queue[i]
        i += 1
        qms, sm, qrs, sr = visited[qm, qr]
        for isym, (qmn, om) in enumerate(zip(trans_m[qm], outs_m[qm])):
            final, *state_r = states_r[qr]
            if final:
                return True, (qms, sm, qrs, sr)
            qrn = states_r[qr][ALPHABET.index(om) + 1]
            if (qmn, qrn) not in visited:
                visited[qmn, qrn] = (
                    qms + [qmn],
                    sm + ALPHABET[isym],
                    qrs + [qrn],
                    sr + om,
                )
                queue.append((qmn, qrn))

    return False, None


if __name__ == '__main__':
    main()
