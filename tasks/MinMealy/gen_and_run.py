#!/usr/bin/env python3

import dmgraphs
import random
import sys


MAX_STATES = 3000
MAX_INSYMBOLS = 26
MAX_OUTSYMBOLS = 50
COMPRESS_RATIO = 0.75


def adjust_range(val, min_, max_):
    return min(max(min_, val), max_)


def main():
    param = sys.argv[-1]
    if param == 'task':
        trans_table = [[1, 2, 3],
                       [3, 4, 1],
                       [3, 4, 2],
                       [3, 0, 4],
                       [4, 4, 3]]
        outs_table = [['x', 'x', 'y'],
                      ['y', 'x', 'x'],
                      ['y', 'x', 'x'],
                      ['x', 'x', 'y'],
                      ['x', 'y', 'x']]
        auto_inflated = 0, trans_table, outs_table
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

        nstates_src = int(COMPRESS_RATIO * nstates)
        auto_src = dmgraphs.gen_mealy(nstates_src, nins, nouts)
        auto_inflated = dmgraphs.inflate(*auto_src, nstates)

    auto_min = minimize(*auto_inflated)
    trans_table_c, outs_table_c = dmgraphs.canonic(*auto_min)

    with open('input.txt', 'w') as f:
        dmgraphs.print_mealy_automata_as_input(*auto_inflated, f)

    with open('expected-output.txt', 'w') as f:
        dmgraphs.print_mealy_automata_as_dot(0, trans_table_c, outs_table_c, f)


class State:
    def __init__(self, i, trans_line, outs_line):
        self.i = i
        self.trans = trans_line
        self.outs = outs_line
        self.parent = None
        self.depth = 0

    def singleset(self):
        self.parent = self
        self.depth = 0

    def find(self):
        if self != self.parent:
            self.parent = self.parent.find()
        return self.parent

    def union(lhs, rhs):
        if lhs.depth > rhs.depth:
            rhs.find().parent = lhs
        else:
            lhs.find().parent = rhs
            if lhs.depth == rhs.depth:
                rhs.depth += 1


def minimize(q0, trans_table, outs_table):
    nstates, nins = dmgraphs.valid_automata(q0, trans_table, outs_table)
    states = [State(i, trans_table[i], outs_table[i])
              for i in range(nstates)]

    m, pi = split1(states, nins)
    while True:
        mnew, pi = split(states, nins, pi)
        if m == mnew:
            break
        m = mnew

    rep_for_new = sorted(set(q.i for q in pi))
    new_for_rep = dict((r, n) for n, r in enumerate(rep_for_new))
    assert m == len(rep_for_new) == len(new_for_rep)

    q0_min = new_for_rep[pi[q0].i]
    trans_table_min = [[new_for_rep[pi[q].i] for q in trans_table[rep]]
                       for rep in rep_for_new]
    outs_table_min = [outs_table[rep] for rep in rep_for_new]

    return q0_min, trans_table_min, outs_table_min


def split1(states, nins):
    m = len(states)
    for q in states:
        q.singleset()

    for i, q1 in enumerate(states):
        for j in range(i + 1, len(states)):
            q2 = states[j]
            if q1.find() != q2.find():
                for sym in range(nins):
                    if q1.outs[sym] != q2.outs[sym]:
                        break
                else:
                    q1.union(q2)
                    m -= 1

    pi = [q.find() for q in states]
    return m, pi


def split(states, nins, pi):
    m = len(states)
    for q in states:
        q.singleset()

    for i, q1 in enumerate(states):
        for j in range(i + 1, len(states)):
            q2 = states[j]
            if pi[q1.i] == pi[q2.i] and q1.find() != q2.find():
                for sym in range(nins):
                    w1 = q1.trans[sym]
                    w2 = q2.trans[sym]
                    if pi[w1] != pi[w2]:
                        break
                else:
                    q1.union(q2)
                    m -= 1

    pi = [q.find() for q in states]
    return m, pi


if __name__ == '__main__':
    main()
