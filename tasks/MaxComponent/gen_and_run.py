#!/usr/bin/env python3

import dmgraphs
import random
import sys


MAX_VERTICES = 3*10**5
MAX_EDGES = 3*10**5


def main():
    param = sys.argv[-1]

    if param == 'task':
        nvert = 7
        edges = [(0, 1), (0, 5), (1, 5), (1, 4), (5, 4), (2, 3), (3, 6)]
        maxcomp = dmgraphs.Component([0, 1, 4, 5],
                                     {(0, 1), (0, 5), (1, 5), (1, 4), (5, 4)})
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

        key = lambda c: (len(c.vertices), len(c.edges), -min(c.vertices))
        maxcomp = max(components, key=key)

    with open('input.txt', 'w') as f:
        print(nvert, file=f)
        print(len(edges), file=f)
        for e in edges:
            print(*e, file=f)

    with open('expected-output.txt', 'w') as f:
        print('graph {', file=f)
        vertices = set(maxcomp.vertices)
        for v in range(nvert):
            if v in vertices:
                print('   ', v, '[color = red]', file=f)
            else:
                print('   ', v, file=f)
        for e in edges:
            if e in maxcomp.edges:
                print('   ', e[0], '--', e[1], '[color = red]', file=f)
            else:
                print('   ', e[0], '--', e[1], file=f)
        print('}', file=f)


if __name__=='__main__':
    main()
