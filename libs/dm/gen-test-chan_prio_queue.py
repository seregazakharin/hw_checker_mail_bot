#!/usr/bin/env python3

import random
import sys


MAX_OPS = 100


def adjust_range(val, min_, max_):
    return int(min(max(min_, val), max_))


def main():
    param = sys.argv[-1]

    try:
        nops = int(param)
        nops = adjust_range(nops, 1, MAX_OPS)
    except ValueError:
        nops = random.randint(1, MAX_OPS)

    operations = gen_operations(nops)
    source = format_source(operations)

    with open('chan_prio_queue_test.go', 'w') as out:
        print(source, file=out)


def gen_operations(nops):
    queue = []
    operations = []
    while len(operations) < nops:
        next_op = []
        if len(operations) + len(queue) < nops:
            next_op.append('PUSH')
        if len(queue) > 0:
            next_op.append('POP')
        op = random.choice(next_op)
        if op == 'PUSH':
            value = random.randint(-1000, 1000)
            queue.append(value)
            queue.sort()
        else:
            value = queue.pop()
        operations.append((op, value))
    return operations


def format_source(operations):
    was_pop = False
    for i, (op, value) in enumerate(operations):
        assert op in ('PUSH', 'POP')
        if op == 'PUSH':
            operations[i] = OPERATION_PUSH.format(value=value)
        else:
            was_pop = True
            operations[i] = OPERATION_POP.format(value=value)

    operations = '\n'.join(operations)
    pop_vars = POP_VARS if was_pop else ''
    return SOURCE.format(pop_vars=pop_vars, operations=operations)


SOURCE = '''
package main

import "testing"

func TestPriorityQueue(t *testing.T) {{
\tvar in = make(chan int)
\tvar out = make(chan int)
{pop_vars}

\tgo PriorityQueue(in, out)

{operations}

}}
'''.strip()

POP_VARS = '''
\tvar value int
\tvar ok bool
'''.strip('\n')

OPERATION_PUSH = '''
\tin <- {value}
'''.strip('\n')


OPERATION_POP = '''
\tvalue, ok = <-out
\tif !ok {{
\t\tt.Error("Канал не должен быть пустым")
\t}}
\tif value != {value} {{
\t\tt.Errorf("Неожиданное значение %d, ожидалось %d", value, {value})
\t}}
'''.strip('\n')


if __name__=='__main__':
    main()
