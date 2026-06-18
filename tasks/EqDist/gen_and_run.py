#!/usr/bin/env python3

import dmgraphs
import math
import random
import sys


MAX_VERTICES = 10**5
MAX_EDGES = 3 * 10**5


def main():
    param = sys.argv[-1]

    if param.endswith('+'):
        ok = True
        param = param[:-1]
    elif param.endswith('-'):
        ok = False
        param = param[:-1]
    else:
        ok = random.choice((True, False))

    try:
        nvert, nedges = map(int, map(float, param.split('/')))
        nvert = min(max(2, nvert), MAX_VERTICES)
        nedges = min(nvert * (nvert - 1) // 2, nedges, MAX_EDGES)
    except ValueError:
        nvert = dmgraphs.gen_exp_in_range(MAX_VERTICES)
        nvert = max(2, nvert)
        max_edges = min(nvert * (nvert - 1) // 2, MAX_EDGES)
        nedges = random.randint(0, max_edges)

    while True:
        ncomp = 1 if ok or random.choice((True, False)) else 0
        components = dmgraphs.gen_components(nvert, nedges, ncomp)
        edges = dmgraphs.glue_components(components)
        nbases = random.randint(2, min(nvert, int(math.log2(nvert))))

        bases = set()
        while len(bases) < nbases:
            v = random.randrange(nvert)
            bases.add(v)

        eq_dists = find_eq_dist(nvert, edges, bases)

        if ok == (len(eq_dists) > 0):
            break

    with open('input.txt', 'w') as f:
        print(nvert, file=f)
        print(len(edges), file=f)
        for e in edges:
            print(*e, file=f)
        print(nbases, file=f)
        print(*bases, file=f)

    with open('expected-output.txt', 'w') as f:
        if eq_dists:
            print(*eq_dists, file=f)
        else:
            print('-', file=f)

    with open('comment.txt', 'w') as f:
        eq_dists = set(eq_dists)
        print('graph {', file=f)
        for v in range(nvert):
            color = 'color=red, ' if v in bases else ''
            shape = 'doublecircle' if v in eq_dists else 'circle'
            print(f'    {v} [{color}shape={shape}]', file=f)
        for i, j in edges:
            print(f'    {i} -- {j}', file=f)
        print('}', file=f)


class Vertex:
    def __init__(self, no, nbases):
        self.no = no
        self.next = []
        self.depth = [None] * nbases

    def is_eq_dist(self):
        depth = self.depth
        return (depth[0] != None
                and all(depth[i - 1] == depth[i] for i in range(1, len(depth))))


class Queue:
    def __init__(self):
        self.items = []
        self.start = 0

    def enqueue(self, value):
        self.items.append(value)

    def empty(self):
        return self.start == len(self.items)

    def dequeue(self):
        value = self.items[self.start]
        self.start += 1
        return value


def find_eq_dist(nvert, edges, bases):
    graph = [Vertex(i, len(bases)) for i in range(nvert)]
    for i, j in edges:
        graph[i].next.append(graph[j])
        graph[j].next.append(graph[i])

    for i, base in enumerate(bases):
        bfs(graph, i, base)

    return sorted(v.no for v in graph if v.is_eq_dist())


def bfs(graph, base_no, base):
    queue = Queue()
    w = graph[base]
    w.depth[base_no] = 0
    queue.enqueue(w)
    while not queue.empty():
        v = queue.dequeue()
        for u in v.next:
            if u.depth[base_no] == None:
                u.depth[base_no] = v.depth[base_no] + 1
                queue.enqueue(u)


if __name__ == '__main__':
    main()
