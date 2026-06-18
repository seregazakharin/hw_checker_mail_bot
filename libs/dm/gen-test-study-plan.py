#!/usr/bin/env python3

import dmgraphs
import random
import sys


MIN_VERTICES = 1
MAX_VERTICES = 100
MIN_EDGES = 0
MAX_EDGES = 100


def adjust_range(val, min_, max_):
    return min(max(min_, val), max_)


def main():
    param = sys.argv[-1]

    if param == 'task':
        nextss = [[], [1], [2], [3], [4], [4], [6], [7], [], [3, 5, 9]]
        vertices = [Vertex(i) for i, _ in enumerate(nextss)]
        for v, nexts in zip(vertices, nextss):
            for next_ in nexts:
                v.add_next(vertices[next_ - 1])
    else:
        while True:
            mode = None
            if param[0] in 'dca':
                mode = {'d': 'no-cycle', 'c': 'cycle', 'a': 'any'}[param[0]]
                param = param[1:]

            try:
                nvertices, nedges = map(int, map(float, param.split('/')))
                nvertices = adjust_range(nvertices, MIN_VERTICES, MAX_VERTICES)
                nedges = adjust_range(nedges, MIN_EDGES, MAX_EDGES)
            except ValueError:
                nvertices = random.randint(MIN_VERTICES, MAX_VERTICES)
                nedges = random.randint(MIN_EDGES, MAX_EDGES)

            nedges = min(nedges, nvertices * (nvertices - 1) // 2)
            vertices, edges = make_digraph(nvertices, nedges)

            sccs = [Vertex(i, c) for i, c in enumerate(tarjan(vertices))]

            for scc in sccs:
                for vertex in scc.val:
                    for next_vertex in vertex.next:
                        scc_next = sccs[next_vertex.comp]
                        if scc != scc_next:
                            scc.add_next(scc_next)

            mode = mode or random.choice(('no-cycle', 'any'))
            if mode == 'no-cycle':
                vertices = sccs
                break
            elif mode == 'cycle' and len(vertices) > len(sccs):
                break
            else:
                break

    with open('input.txt', 'w') as f:
        print(len(vertices), file=f)
        for i, v in enumerate(vertices):
            print(len(v.next), *(n.index + 1 for n in v.next), file=f)

    with open('comment.dot', 'w') as f:
        print('digraph {', file=f)
        for v in vertices:
            idx = v.index + 1
            print(f'    {idx} [label = "{idx}"]', file=f)
            for prev in v.next:
                pidx = prev.index + 1;
                print(f'    {pidx} -> {idx}', file=f)
        print('}', file=f)

    nsem = make_plan(vertices)

    with open('expected-output.txt', 'w') as f:
        if nsem is not None:
            print(nsem, file=f)
        else:
            print('cycle', file=f)


class Vertex:
    def __init__(self, index, val=(), next_=()):
        self.index = index
        self.val = val
        self.next = list(next_)
        self.comp = None
        self.T1 = None
        self.low = None
        self.incount = 0

    def add_next(self, vertex):
        if vertex not in self.next:
            self.next.append(vertex)
            vertex.incount += 1

    def __repr__(self):
        next_ = [n.index for n in self.next]
        return f'<Vertex {self.index}, {self.val}, {next_!r}, {self.incount}>'


def make_digraph(nvertices, nedges):
    components = dmgraphs.gen_components(nvertices, nedges)
    edges = dmgraphs.glue_components(components)
    vertices = [Vertex(i) for i in range(nvertices)]
    task_edges = []

    for i, j in edges:
        from_, to = (i, j) if random.random() < 0.5 else (j, i)
        vertices[from_].add_next(vertices[to])
        task_edges.append((from_, to))

    return vertices, task_edges


def tarjan(vertices):
    time = 1
    components = []

    for v in vertices:
        v.T1 = 0
        v.comp = -1

    stack = []
    def visit_vertex(v, time):
        v.T1 = time
        v.low = time
        time += 1
        stack.append(v)
        for u in v.next:
            if u.T1 == 0:
                time = visit_vertex(u, time)
            if u.comp == -1 and v.low > u.low:
                v.low = u.low

        if v.T1 == v.low:
            scc = []
            while True:
                u = stack.pop()
                u.comp = len(components)
                scc.append(u)
                if u == v:
                    break
            components.append(scc)
        return time

    for v in vertices:
        if v.T1 == 0:
            time = visit_vertex(v, time)

    return components


def make_plan(vertices):
    nsems = 0
    while vertices:
        avail = [v for v in vertices if len(v.next) == 0]

        if not avail:
            return None

        nsems += 1
        locked = [v for v in vertices if len(v.next) != 0]
        for v in locked:
            v.next = [n for n in v.next if n not in avail]

        vertices = locked
    return nsems


if __name__ == '__main__':
    while True:
        try:
            main()
            break
        except RecursionError:
            continue
