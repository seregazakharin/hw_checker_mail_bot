#!/usr/bin/env python3

import dmgraphs
import random
import sys


MIN_VERTICES = 1
MAX_VERTICES = 10000
MIN_EDGES = 0
MAX_EDGES = 10000


def adjust_range(val, min_, max_):
    return min(max(min_, val), max_)


def main():
    param = sys.argv[-1]

    if param == 'task':
        nvertices = 7
        edges = [(0, 1, 200), (1, 2, 150), (0, 3, 100), (1, 4, 170), (1, 5, 180),
                 (2, 5, 100), (3, 4, 240), (3, 6, 380), (4, 6, 210), (5, 6, 260)]
    else:
        try:
            nvertices, nedges = map(int, map(float, param.split('/')))
            nvertices = adjust_range(nvertices, MIN_VERTICES, MAX_VERTICES)
            nedges = adjust_range(nedges, MIN_EDGES, MAX_EDGES)
        except ValueError:
            while True:
                nvertices = random.randint(MIN_VERTICES, MAX_VERTICES)
                nedges = random.randint(MIN_EDGES, MAX_EDGES)
                if nedges >= nvertices - 1:
                    break

        nedges = adjust_range(nedges, MIN_EDGES, nvertices * (nvertices - 1) // 2)

        components = dmgraphs.gen_components(nvertices, nedges, ncomp=1)
        edges = [(i, j, random.randint(1, 999))
                 for i, j in dmgraphs.glue_components(components)]

    min_len = prim(nvertices, edges)

    with open('input.txt', 'w') as f:
        print(nvertices, file=f)
        print(len(edges), file=f)
        for edge in edges:
            print(*edge, file=f)

    with open('expected-output.txt', 'w') as f:
        print(min_len, file=f)


class Vertex:
    def __init__(self):
        self.index = -1
        self.key = None
        self.value = None
        self.edges = []


def prim(nvertices, edges):
    vertices = [Vertex() for _ in range(nvertices)]
    for i, j, w in edges:
        vertices[i].edges.append((vertices[j], w))
        vertices[j].edges.append((vertices[i], w))

    min_len = 0
    queue = dmgraphs.PriorityQueue()
    v = random.choice(vertices)
    while True:
        v.index = -2
        for u, a in v.edges:
            if u.index == -1:
                u.key = a
                u.value = v
                queue.insert(u)
            elif u.index != -2 and a < u.key:
                u.key = a
                u.value = v
                queue.sieve(u.index)
        if queue.empty():
            break
        v = queue.extract_min()
        min_len += v.key

    return min_len


if __name__ == '__main__':
    main()
