#!/usr/bin/env python3

import dmgraphs
import random
import sys


MAX_USERS = 100
MAX_COMPONENTS = 10
MAX_PAIRS = 2000
MAX_QUERIES = 3000


def adjust_range(val, min_, max_):
    return int(min(max(min_, val), max_))


def main():
    param = sys.argv[-1]

    try:
        nusers, npairs, ncomps, nqueries \
                = map(int, map(float, param.split('/')))
        nusers = adjust_range(nusers, 1, MAX_USERS)
        ncomps = adjust_range(ncomps, 1, MAX_COMPONENTS)
        npairs = adjust_range(npairs, 1, MAX_PAIRS)
        nqueries = adjust_range(nqueries, 1, MAX_QUERIES)
    except ValueError:
        nusers = random.randint(1, MAX_USERS)
        ncomps = random.randint(1, MAX_COMPONENTS)
        npairs = random.randint(1, MAX_PAIRS)
        nqueries = random.randint(1, MAX_QUERIES)

    nqueries = min(nqueries, nusers * (nusers + 1) // 2)
    comps = dmgraphs.gen_components(nusers, npairs, ncomps)
    pairs = [pair for comp in comps for pair in comp.edges]
    matrix, inf = build_matrix(pairs, nusers)
    queries = gen_queries(nusers, nqueries)
    answers = perform_queries(matrix, queries, inf)

    with open('input.txt', 'w') as f:
        print(nusers, file=f)
        for pair_set in (pairs, queries):
            print(file=f)
            print(len(pair_set), file=f)
            for pair in pair_set:
                print(*pair, file=f)

    with open('expected-output.txt', 'w') as f:
        print(*answers, sep='\n', file=f)

    if len(pairs) <= 50:
        with open('comment.dot', 'w') as f:
            print('graph {', file=f)
            for x, y in pairs:
                print(f'    {x} -- {y}', file=f)
            print('}', file=f)


def build_matrix(pairs, nusers):
    INF = nusers + 1
    dists = [[(INF if i != j else 0) for j in range(nusers)]
             for i in range(nusers)]

    for i, j in pairs:
        dists[i][j] = 1
        dists[j][i] = 1

    while True:
        new = [[INF for _ in range(nusers)] for _ in range(nusers)]

        for i in range(nusers):
            for k in range(nusers):
                dist = INF
                for j in range(nusers):
                    dist = min(dist, dists[i][j] + dists[j][k])
                new[i][k] = dist

        if new == dists:
            return dists, INF

        dists = new


def gen_queries(nusers, nqueries):
    queries = [(x, y) for x in range(nusers) for y in range(x)]
    random.shuffle(queries)
    return queries[:nqueries]


def perform_queries(matrix, queries, inf):
    answer = lambda val: val if val != inf else '-'
    return [answer(matrix[x][y]) for x, y in queries]


if __name__ == '__main__':
    main()
