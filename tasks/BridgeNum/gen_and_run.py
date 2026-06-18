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
        nbridges = 2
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
        nbridges = count_bridges(nvert, edges)

    with open('input.txt', 'w') as f:
        print(nvert, file=f)
        print(len(edges), file=f)
        for e in edges:
            print(*e, file=f)

    with open('expected-output.txt', 'w') as f:
        print(nbridges, file=f)


class Vertex:
    def __init__(self, no):
        self.no = no
        self.next = []
        self.mark = 'w'
        self.parent = None
        self.comp = -1


def count_bridges(nvert, edges):
    vertices = [Vertex(i) for i in range(nvert)]
    for i, j in edges:
        vertices[i].next.append(vertices[j])
        vertices[j].next.append(vertices[i])

    queue = []
    dfs1(vertices, queue)
    dfs2(vertices, queue)

    return sum(vertices[i].comp != vertices[j].comp for i, j in edges)


def dfs1(vertices, queue):
    stack = []
    for w in vertices:
        if w.mark == 'w':
            w.parent = None
            stack.append(w)
            while stack:
                v = stack.pop()
                if v.mark == 'w':
                    v.mark = 'b'
                    queue.append(v)
                    stack.append(v)
                    for u in v.next:
                        if u.mark == 'w':
                            u.parent = v
                            stack.append(u)


def dfs2(vertices, queue):
    component = 0
    stack = []
    for w in queue:
        if w.comp == -1:
            stack.append(w)
            while stack:
                v = stack.pop()
                if v.comp == -1:
                    v.comp = component
                    for u in v.next:
                        if u.comp == -1 and u.parent != v:
                            stack.append(u)
            component += 1


if __name__=='__main__':
    main()
