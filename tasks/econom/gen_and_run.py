#!/usr/bin/env python3

import random
import sys


TASKS = {
    't1': ('x', 0),
    't2': ('($xy)', 1),
    't3': ('($(@ab)c)', 2),
    't4': ('(#i($jk))', 2),
    't5': ('(#($ab)($ab))', 2),
    't6': ('(@(#ab)($ab))', 3),
    't7': ('(#($a($b($cd)))(@($b($cd))($a($b($cd)))))', 5),
    't8': ('(#($(#xy)($(#ab)(#ab)))(@z($(#ab)(#ab))))', 6),
}

ALPHABET = 'abcdefghijklmnopqrstuvwxyz'
OPS = '@#$'


def main():
    param = sys.argv[-1]

    if param in TASKS:
        expr, nops = TASKS[param]
    else:
        if param.startswith('o'):
            alphabet = random.choice(ALPHABET)
            ops = random.choice('@#$')
            param = param[1:]
        else:
            alphabet = ALPHABET
            ops = OPS

        if param.endswith('+'):
            interest = True
            param = param[:-1]
        elif param.endswith('-'):
            interest = False
            param = param[:-1]
        else:
            interest = random.choice((True, True, False))

        try:
            max_depth = int(param)
        except ValueError:
            max_depth = random.randint(1, 15)

        interest = interest and (max_depth > 1)

        while True:
            expr, nops = gen_expr(max_depth, ops, alphabet)
            actual_nops = sum((c in ops) for c in expr)
            actual_interest = nops < actual_nops
            if interest == actual_interest:
                break

    with open('input.txt', 'w') as f:
        print(expr, file=f)

    with open('expected-output.txt', 'w') as f:
        print(nops, file=f)


def gen_expr(max_depth, ops, alphabet):
    exprs = []
    triples = []
    triple_ids = {}

    def rec(depth):
        if depth > 0 and random.random() < depth / max_depth:
            new_or_exist = random.choice(triples + list('NNN'))
            if new_or_exist == 'N':
                op = random.choice(ops)
                e1, id1, ops1 = rec(depth - 1)
                e2, id2, ops2 = rec(depth - 1)
                triple = (op, id1, id2)

                if triple in triple_ids:
                    id_ = triple_ids[triple]
                    return exprs[id_], id_, 0
                else:
                    id_ = len(exprs)
                    expr = f'({op}{e1}{e2})'
                    exprs.append(expr)
                    triples.append(triple)
                    triple_ids[triple] = id_
                    return expr, id_, 1 + ops1 + ops2
            else:
                id_ = triple_ids[new_or_exist]
                return exprs[id_], id_, 0
        else:
            x = random.choice(alphabet)
            return x, x, 0

    expr, id_, nops = rec(max_depth)
    return expr, nops


if __name__=='__main__':
    main()
