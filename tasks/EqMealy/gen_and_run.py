#!/usr/bin/env python3

import dmgraphs
import random
import sys


MAX_STATES = 3000
MAX_INSYMBOLS = 50
MAX_OUTSYMBOLS = 50
COMPRESS_RATIO = 0.75


def adjust_range(val, min_, max_):
    return min(max(min_, val), max_)


def main():
    param = sys.argv[-1]

    mode_map = {
        '+': gen_positive,
        '-': gen_negative,
        '@': gen_random,
    }
    mode_signs = tuple(mode_map)

    for mode in mode_signs:
        if param.startswith(mode):
            param = param[1:]
            break
    else:
        mode = random.choice(mode_signs)

    try:
        nstates, nins, nouts = map(int, map(float, param.split('/')))
        nstates = adjust_range(nstates, 1, MAX_STATES)
        nins = adjust_range(nins, 2, MAX_INSYMBOLS)
        nouts = adjust_range(nouts, 1, MAX_OUTSYMBOLS)
    except ValueError:
        nstates = random.randint(1, MAX_STATES)
        nins = random.randint(2, MAX_INSYMBOLS)
        nouts = random.randint(1, MAX_OUTSYMBOLS)

    auto1, auto2, result, diff_path = mode_map[mode](nstates, nins, nouts)

    with open('input.txt', 'w') as f:
        dmgraphs.print_mealy_automata_as_input(*auto1, f)
        dmgraphs.print_mealy_automata_as_input(*auto2, f)

    with open('expected-output.txt', 'w') as f:
        print('EQUAL' if result else 'NOT EQUAL', file=f)

    if diff_path:
        with open('comment.txt', 'w') as f:
            print('Эти автоматы различаются строкой символов', file=f)
            print(*diff_path, file=f)


def gen_positive(nstates, nins, nouts):
    nstates_src = int(COMPRESS_RATIO * nstates)
    auto_src = dmgraphs.gen_mealy(nstates_src, nins, nouts)
    auto_inflated1 = dmgraphs.inflate(*auto_src, nstates + random.randint(0, 3))
    auto_inflated2 = dmgraphs.inflate(*auto_src, nstates + random.randint(0, 3))
    return auto_inflated1, auto_inflated2, True, None


def gen_negative(nstates, nins, nouts):
    nstates_src = int(COMPRESS_RATIO * nstates)
    auto_src1 = dmgraphs.gen_mealy(nstates_src, nins, nouts)
    auto_src2 = mutate(*auto_src1)
    auto_inflated1 = dmgraphs.inflate(*auto_src1, nstates + random.randint(0, 3))
    auto_inflated2 = dmgraphs.inflate(*auto_src2, nstates + random.randint(0, 3))
    result, comment = compare_automata(auto_src1, auto_src2, nins)
    return auto_inflated1, auto_inflated2, result, comment


def mutate(q0, trans_table, outs_table):
    trans_table = list(trans_table)
    outs_table = list(outs_table)

    while True:
        table = random.choice((trans_table, outs_table))
        line_pos = random.randrange(len(table))
        line = list(table[line_pos])
        new_line = list(line)
        random.shuffle(new_line)
        if line != new_line:
            table[line_pos] = new_line
            break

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
    q01, trans_table1, outs_table1 = auto1
    q02, trans_table2, outs_table2 = auto2

    queue = Queue()
    queue.enqueue((q01, q02, ()))
    traversed = set()
    while queue:
        q1, q2, path = queue.dequeue()
        if (q1, q2) not in traversed:
            traversed.add((q1, q2))
            tl1 = trans_table1[q1]
            tl2 = trans_table2[q2]
            ol1 = outs_table1[q1]
            ol2 = outs_table2[q2]

            for sym in range(nins):
                o1 = ol1[sym]
                o2 = ol2[sym]
                new_path = path + (sym,)
                if o1 != o2:
                    return False, new_path

                n1 = tl1[sym]
                n2 = tl2[sym]
                if (n1, n2) not in traversed:
                    queue.enqueue((n1, n2, new_path))

    return True, None


def gen_random(nstates, nins, nouts):
    nstates_src = int(COMPRESS_RATIO * nstates)
    auto_src1 = dmgraphs.gen_mealy(nstates_src, nins, nouts)
    auto_src2 = dmgraphs.gen_mealy(nstates_src, nins, nouts)
    auto_inflated1 = dmgraphs.inflate(*auto_src1, nstates + random.randint(0, 3))
    auto_inflated2 = dmgraphs.inflate(*auto_src2, nstates + random.randint(0, 3))
    result, comment = compare_automata(auto_src1, auto_src2, nins)
    return auto_inflated1, auto_inflated2, result, comment


if __name__ == '__main__':
    main()
