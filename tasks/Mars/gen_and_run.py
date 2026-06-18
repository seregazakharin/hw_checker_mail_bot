#!/usr/bin/env python3

import random
import sys


MAX_VERTICES = 25


TASK ='''
8
- - + - - - - -
- - - + - - - -
+ - - - - - - +
- + - - - + - -
- - - - - - - -
- - - + - - - -
- - - - - - - +
- - + - - - + -
'''.strip()

ANS = '1 2 6 8'


def main():
    param = sys.argv[-1]
    if param == 'task':
        with open('input.txt', 'w') as f:
            print(TASK, file=f)
        with open('expected-output.txt', 'w') as f:
            print(ANS, file=f)
        return

    if param.endswith('+'):
        ok = True
        param = param[:-1]
    elif param.endswith('-'):
        ok = False
        param = param[:-1]
    else:
        ok = random.choice((True, False))
    
    try:
        nvert = int(param)
        nvert = min(max(nvert, 2), MAX_VERTICES)
    except ValueError:
        nvert = random.randint(2, MAX_VERTICES)

    if nvert == 2:
        ok = True

    if ok:
        edges, solution = gen_positive(nvert)

        with open('expected-output.txt', 'w') as f:
            print(*solution, file=f)
    else:
        edges, uneven_edge = gen_negative(nvert)

        with open('expected-output.txt', 'w') as f:
            print('No solution', file=f)

        with open('comment.txt', 'w') as fc:
            print('Нечётный цикл содержит ребро', uneven_edge, file=fc)

    with open('input.txt', 'w') as f:
        print(nvert, file=f)
        for i in range(1, nvert + 1):
            line = ['+' if (i, j) in edges or (j, i) in edges else '-'
                    for j in range(1, nvert + 1)]
            print(*line, file=f)


def gen_bipartite(nvert):
    while True:
        left, right = set(), set()
        for i in range(1, nvert + 1):
            random.choice((left, right)).add(i)

        if len(left) == 0 or len(right) == 0:
            continue
        break

    all_edges = [(i, j) for i in left for j in right]
    nedges = random.randint(0, len(all_edges))
    random.shuffle(all_edges)
    edges = set(all_edges[:nedges])
    return left, right, edges


def extract_components(left, right, biedges):
    edges = {}
    for i, j in biedges:
        edges.setdefault(i, [])
        edges[i].append(j)
        edges.setdefault(j, [])
        edges[j].append(i)

    untraversed = left | right
    def dfs(v):
        if v not in untraversed:
            return set()
        untraversed.remove(v)

        accessed = { v }
        for dest in edges.get(v, ()):
            accessed |= dfs(dest)

        return accessed

    components = []
    for v in range(1, len(left) + len(right) + 1):
        if v in untraversed:
            component = dfs(v)
            components.append((component & left, component & right))
    return edges, components


def gen_positive(nvert):
    left, right, biedges = gen_bipartite(nvert)
    edges, components = extract_components(left, right, biedges)

    ncomp = len(components)
    def groups():
        for bits in range(2**ncomp):
            group = set()
            for i in range(ncomp):
                group |= components[i][bits & 1]
                bits >>= 1
            yield sorted(group)

    def group_key(group):
        return abs(len(group) - nvert / 2), len(group), group

    return biedges, min(groups(), key=group_key)


def gen_negative(nvert):
    while True:
        left, right, edges = gen_bipartite(nvert)
        _, components = extract_components(left, right, edges)
        components = [i for i, j in components] + [j for i, j in components]
        components = [c for c in components if len(c) >= 2]

        if components != []:
            break

    part = list(random.choice(components))
    while True:
        i = random.choice(part)
        j = random.choice(part)
        if i != j:
            break
    return edges | { (i, j) }, (i, j)


if __name__=='__main__':
    main()
