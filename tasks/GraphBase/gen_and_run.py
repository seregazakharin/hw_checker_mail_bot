#!/usr/bin/env python3

import dmgraphs
import random
import sys


MIN_VERTICES = 1
MAX_VERTICES = 10000
MIN_EDGES = 0
MAX_EDGES = 10000
EDGES_IN_LINE = 6


def adjust_range(val, min_, max_):
    return min(max(min_, val), max_)


def main():
    param = sys.argv[-1]

    if param == 'task':
        nvertices = 22
        edges = [( 0,  8), ( 1,  3), ( 1, 10), ( 2, 11), ( 2, 13), ( 3, 14),
                 ( 4,  6), ( 4, 16), ( 5, 17), ( 6, 19), ( 8,  1), ( 8,  9),
                 ( 9,  0), ( 9,  2), (10,  1), (10,  4), (11, 12), (12,  2),
                 (12,  4), (13,  5), (13, 12), (14, 15), (15,  3), (15,  6),
                 (16,  4), (16,  7), (17,  7), (17, 18), (18,  5), (19,  6),
                 (20, 21), (21, 18), (21, 20)]
        vertices = [Vertex(i) for i in range(nvertices)]
        for from_, to in edges:
            vertices[from_].add_next(vertices[to])
    else:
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

    cond_base = [comp for comp in sccs if comp.incount == 0]
    base = sorted(min(v.index for v in comp.val) for comp in cond_base)

    with open('input.txt', 'w') as f:
        print(nvertices, file=f)
        print(len(edges), file=f)
        int_width = len(str(nvertices))
        fmt_int = lambda val: str(val).rjust(int_width)
        fmt_edge = lambda edge: ' '.join(map(fmt_int, edge))
        for offset in range(0, len(edges), EDGES_IN_LINE):
            line = edges[offset:offset + EDGES_IN_LINE]
            print('    '.join(map(fmt_edge, line)), file=f)

    with open('expected-output.txt', 'w') as f:
        print(*base, file=f)

    with open('comment.txt', 'w') as f:
        print('/* В скобках указаны номера компонент сильной связности,',
              'двойной кружок — база. */', file=f)
        print('digraph {', file=f)
        for v in vertices:
            idx = v.index
            shape = 'doublecircle' if v.index in base else 'circle'
            n = '\\n' if idx > 99 or v.comp > 99 else ' '
            print(f'    {idx} [label = "{idx}{n}({v.comp})", shape = {shape}]',
                  file=f)
        for from_, to in edges:
            print(f'    {from_} -> {to}', file=f)
        print('}', file=f)


class Vertex:
    def __init__(self, index, val = ()):
        self.index = index
        self.val = val
        self.next = []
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

if __name__ == '__main__':
    while True:
        try:
            main()
            break
        except RecursionError:
            continue
