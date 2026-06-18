#!/usr/bin/env python3

import dmgraphs
import random
import sys


MAX_STATES = 100
MAX_INSYMBOLS = 26
FINITE_FREQ = 10
COMPRESS_RATIO = 0.75


def adjust_range(val, min_, max_):
    return min(max(min_, val), max_)


def main():
    param = sys.argv[-1]

    mode_map = {
        '+': gen_positive,
        '-': gen_negative,
        '@': gen_random,
        'task': gen_task,
    }
    mode_signs = tuple(mode_map.keys() - {'task'})

    for mode in mode_signs:
        if param.startswith(mode):
            param = param.removeprefix(mode)
            break
    else:
        mode = random.choice(mode_signs)

    try:
        nstates, nins, finfreq = map(int, map(float, param.split('/')))
        nstates = adjust_range(nstates, 2, MAX_STATES)
        nins = adjust_range(nins, 2, MAX_INSYMBOLS)
        finfreq = adjust_range(finfreq, 2, FINITE_FREQ)
    except ValueError:
        nstates = random.randint(2, MAX_STATES)
        nins = random.randint(2, MAX_INSYMBOLS)
        finfreq = random.randint(2, FINITE_FREQ)

    auto1, auto2, equal, diff_path = mode_map[mode](nstates, nins, finfreq)

    with open('input.txt', 'w') as f:
        print(nins, file=f)
        print_dfa(*dfa_from_mealy(*auto1), f)
        print_dfa(*dfa_from_mealy(*auto2), f)

    with open('expected-output.txt', 'w') as f:
        print('=' if equal else len(diff_path), file=f)

    with open('comment.txt', 'w') as f:
        if equal:
            print('Эти одинаковые автоматы', file=f)
        elif len(diff_path) > 0:
            print('Эти автоматы различаются строкой символов', file=f)
            print(diff_path, file=f)
        else:
            print('Эти автоматы различаются пустой строкой символов', file=f)


# Конечный автомат на N символов строится из автомата Мили для N+1 вхожных
# символов и двух выходных символов (True, False).
# Символ N (счёт начиная с нуля) символизирует конец потока. Выходные символы
# для пары (q, c), 0 <= c < N значения не имеют (обнуляются), выходной
# символ для (q, N) определяет завершаемость состояния q.
# Переход по символу N никогда не выполняется.
#
# finfreq — доля заключительных состояний
#
# Работаем с автоматами Мили, чтобы переиспользовать функции из dmgraphs
# (gen_mealy и inflate).


def gen_mealy_for_dfa(nstates, nins, finfreq):
    nstates = max(nstates, 2)
    while True:
        automata = dmgraphs.gen_mealy(nstates, nins + 1, finfreq)
        final_name = automata[2][0][0]
        nfins = 0
        for outs_line in automata[2]:
            for i in range(len(outs_line) - 1):
                outs_line[i] = False
            outs_line[-1] = outs_line[-1] == final_name
            nfins += outs_line[-1]

        if nfins > 0:
            return automata


def dfa_from_mealy(q0, trans_table, outs_table):
    trans_table = [line[:-1] for line in trans_table]
    finite = [line[-1] for line in outs_table]
    return q0, trans_table, finite


def print_dfa(q0, trans_table, finite, file):
    assert len(trans_table) == len(finite)
    print(len(trans_table), q0, file=file)

    for f, line in zip(finite, trans_table):
        print('-+'[f], *line, file=file)


def gen_positive(nstates, nins, finfreq):
    nstates_src = int(COMPRESS_RATIO * nstates)
    auto_src = gen_mealy_for_dfa(nstates_src, nins, finfreq)
    auto_inflated1 = dmgraphs.inflate(*auto_src, nstates)
    auto_inflated2 = dmgraphs.inflate(*auto_src, nstates)
    return auto_inflated1, auto_inflated2, True, None


def gen_negative(nstates, nins, finfreq):
    while True:
        nstates_src = int(COMPRESS_RATIO * nstates)
        auto_src1 = gen_mealy_for_dfa(nstates_src, nins, finfreq)
        auto_src2 = mutate(*auto_src1)
        auto_inflated1 = dmgraphs.inflate(*auto_src1, nstates)
        auto_inflated2 = dmgraphs.inflate(*auto_src2, nstates)
        equal, diffstr = compare_automata(auto_src1, auto_src2, nins)
        if not equal and len(diffstr) > random.randint(0, 100):
            return auto_inflated1, auto_inflated2, equal, diffstr


def mutate(q0, trans_table, outs_table):
    trans_table = list(trans_table)
    outs_table = list(outs_table)
    nins = len(trans_table[0]) - 1

    if random.choice('tf') == 't' and len(trans_table[0]) > 1:
        while True:
            line_pos = random.randrange(len(trans_table))
            line = trans_table[line_pos]
            new_line = list(line)
            if random.choice('ps') == 'p': # pick, swap
                i = random.randrange(nins)
                line[i] = random.randrange(len(trans_table))
            else:
                i = random.randrange(nins)
                j = random.randrange(nins)
                line[i], line[j] = line[j], line[i]
            if line != new_line:
                trans_table[line_pos] = new_line
                break
    else:
        line_pos = random.randrange(len(outs_table))
        outs_table[line_pos] = list(outs_table[line_pos])
        outs_table[line_pos][-1] = not outs_table[line_pos][-1]

    return q0, trans_table, outs_table


class Queue:
    def __init__(self):
        self.items = []
        self.pos = 0

    def enqueue(self, val):
        self.items.append(val)

    def dequeue(self):
        res = self.items[self.pos]
        self.pos += 1
        return res

    def __bool__(self):
        return len(self.items) != self.pos


def compare_automata(auto1, auto2, nins):
    nins
    q01, trans_table1, outs_table1 = auto1
    q02, trans_table2, outs_table2 = auto2

    queue = Queue()
    queue.enqueue((q01, q02, ''))
    traversed = set()
    while queue:
        q1, q2, path = queue.dequeue()
        if (q1, q2) not in traversed:
            traversed.add((q1, q2))
            tl1 = trans_table1[q1]
            tl2 = trans_table2[q2]

            if outs_table1[q1][-1] != outs_table2[q2][-1]:
                return False, path

            for sym in range(nins):
                new_path = path + chr(ord('a') + sym)
                n1 = tl1[sym]
                n2 = tl2[sym]
                if (n1, n2) not in traversed:
                    queue.enqueue((n1, n2, new_path))

    return True, None


def gen_random(nstates, nins, finfreq):
    nstates_src = int(COMPRESS_RATIO * nstates)
    auto_src1 = gen_mealy_for_dfa(nstates_src, nins, finfreq)
    auto_src2 = gen_mealy_for_dfa(nstates_src, nins, finfreq)
    auto_inflated1 = dmgraphs.inflate(*auto_src1, nstates)
    auto_inflated2 = dmgraphs.inflate(*auto_src2, nstates)
    equal, diffstr = compare_automata(auto_src1, auto_src2, nins)
    return auto_inflated1, auto_inflated2, equal, diffstr


def gen_task(*skip):
    nins = 5
    a1 = [['+', 0, 3, 3, 4, 4],
          ['-', 2, 1, 3, 1, 3],
          ['+', 0, 3, 3, 1, 4],
          ['+', 0, 3, 3, 2, 2],
          ['-', 2, 4, 3, 1, 3]]
    a2 = [['+', 0, 2, 1, 4, 4],
          ['+', 0, 0, 2, 0, 3],
          ['+', 0, 0, 2, 0, 2],
          ['+', 0, 0, 3, 0, 1],
          ['-', 0, 4, 1, 4, 1]]

    make_trans = lambda a: [line[1:] + [0] for line in a]
    make_outs = lambda a: [[False] * nins + [line[0] == '+'] for line in a]
    make_auto = lambda q0, a: (q0, make_trans(a), make_outs(a))

    auto1 = make_auto(1, a1)
    auto2 = make_auto(4, a2)
    equal, diffstr = compare_automata(auto1, auto2, nins)
    return auto1, auto2, equal, diffstr


if __name__ == '__main__':
    main()
