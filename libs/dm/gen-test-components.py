#!/usr/bin/env python3

import dmgraphs
import random
import sys


MAX_VERTICES = 10**6
MAX_EDGES = 10**6


def main():
    param = sys.argv[-1]

    if param == 'task':
        nvert = 7
        edges = [(0, 1), (0, 5), (1, 5), (1, 4), (5, 4), (2, 3), (3, 6)]
        ncomp = 2
    else:
        try:
            nvert, nedges = map(int, map(float, param.split('/')))
            nedges = min(nvert * (nvert - 1) // 2, nedges)
        except ValueError:
            nvert = dmgraphs.gen_exp_in_range(MAX_VERTICES)
            max_edges = min(nvert * (nvert - 1) // 2, MAX_EDGES)
            nedges = random.randint(0, max_edges)

        components = dmgraphs.gen_components(nvert, nedges)
        edges = dmgraphs.glue_components(components)
        ncomp = len(components)

    with open('input.txt', 'w') as f:
        print(nvert, file=f)
        print(len(edges), file=f)
        for e in edges:
            print(*e, file=f)

    with open('expected-output.txt', 'w') as f:
        print(ncomp, file=f)


if __name__=='__main__':
    main()
