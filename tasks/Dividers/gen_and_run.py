#!/usr/bin/env python3

import genexpr
import random
import sys


def main():
    param = sys.argv[-1]
    if param == 'task':
        input_num = 18
    elif param == 'max':
        input_num = 2**31 - 1
    else:
        try:
            input_num = int(param)
        except ValueError:
            input_num = random.randint(1, 2**32 - 1)

    vertices, edges = divider_graph_edges(input_num)

    with open('input.txt', 'w') as f:
        print(input_num, file=f)

    with open('expected-output.txt', 'w') as f:
        print('graph {', file=f)
        for vertex in vertices:
            print(f'    {vertex}', file=f)
        for from_, to in edges:
            print(f'    {from_}--{to}', file=f)
        print('}', file=f)


def divider_graph_edges(num):
    edges = []
    divisors = get_divisors(num)
    scanned = set()
    unscanned = { num }
    while unscanned:
        num = unscanned.pop()
        for div in divisors:
            if num % div == 0:
                next_num = num // div
                edges.append((num, next_num))
                if next_num not in scanned:
                    unscanned.add(next_num)
        scanned.add(num)
    return sorted(scanned, reverse=True), sorted(edges, reverse=True)


def get_divisors(n):
    res = []
    while n % 2 == 0:
        add_new(res, 2)
        n //= 2
    d = 3
    while d*d <= n:
        if n % d == 0:
            add_new(res, d)
            n //= d
        else:
            d += 2
    if n != 1:
        add_new(res, n)
    return res


def add_new(xs, x):
    if not xs or xs[-1] != x:
        xs.append(x)


if __name__=='__main__':
    main()
