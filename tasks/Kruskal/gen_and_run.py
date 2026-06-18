#!/usr/bin/env python3

import math
import random
import sys
from collections import namedtuple


MIN_POINTS = 2
MAX_POINTS = 1000

TASK = [(2, 4), (2, 5), (3, 4), (3, 5), (6, 5), (6, 6),
        (7, 5), (7, 6), (5, 1), (5, 2), (6, 1), (6, 2)]


def main():
    param = sys.argv[-1]
    if param == 'task':
        points = TASK
    else:
        try:
            npoints = int(float(param))
            npoints = min(max(MIN_POINTS, npoints), MAX_POINTS)
        except ValueError:
            npoints = random.randint(MIN_POINTS, MAX_POINTS)

        field_width = max(9, int(npoints**0.75 + 5))
        points = set()
        while len(points) < npoints:
            x = random.randint(1, field_width)
            y = random.randint(1, field_width)
            points.add((x, y))

    tree_size = kruskal(points)

    with open('input.txt', 'w') as f:
        print(len(points), file=f)
        for p in points:
            print(*p, file=f)

    with open('expected-output.txt', 'w') as f:
        print('{:.2f}'.format(tree_size), file=f)


class Set:
    def __init__(self):
        self.parent = self
        self.rank = 0

    def find(self):
        if self.parent != self.parent.parent:
            self.parent = self.parent.find()
        return self.parent

    def union(self, other):
        if self.rank > other.rank:
            self.find().parent = other
        else:
            self.rank = max(self.rank, other.rank + 1)
            other.find().parent = self


class Point(namedtuple('Point', 'x y set')):
    def dist2(self, other):
        dx = self.x - other.x
        dy = self.y - other.y
        return dx**2 + dy**2


def kruskal(points):
    points = [Point(x, y, Set()) for x, y in points]
    edges = sorted((points[i].dist2(points[j]), points[i], points[j])
                   for i in range(len(points)) for j in range(len(points))
                   if i < j)

    tree_size = 0
    for d2, p, q in edges:
        if p.set.find() != q.set.find():
            tree_size += math.sqrt(d2)
            p.set.union(q.set)
    return tree_size


if __name__ == '__main__':
    main()
