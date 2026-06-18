#!/usr/bin/env python3

import dmgraphs
import random
import sys
import time


MIN_POINTS = 1
MAX_POINTS = 400
MIN_SNAKES = 1
MAX_SNAKES = MAX_POINTS // 4
LINE_LEN = 10
TIMEOUT = 10


def parse_ranged_int(param, min_, max_):
    try:
        n = int(param)
        n = min(max(min_, n), max_)
    except ValueError:
        n = random.randint(min_, max_)
    return n


def gen_points(param):
    n = parse_ranged_int(param, MIN_POINTS, MAX_POINTS)
    points = [[random.randint(0, 9) for _ in range(n)] for _ in range(n)]
    return n, points


def main():
    param = sys.argv[-1]
    if param.startswith('s'):
        param = param[1:]
        start = time.time()
        while True:
            n, points = gen_points(param)
            min_len, path, dirmatrix = min_path(n, points)
            expired = time.time() - start
            if expired > TIMEOUT or n <= 4 or len(path) > 2.1 * n:
                break
    else:
        if param == 'task1':
            n = 3
            points = [[2, 1, 3], [5, 8, 2], [7, 1, 6]]
        elif param == 'task2':
            n = 5
            points = [[1, 7, 7, 9, 1],
                      [8, 5, 0, 6, 0],
                      [4, 1, 2, 9, 8],
                      [4, 1, 5, 7, 6],
                      [5, 6, 8, 8, 7]]
        elif param.startswith('L'):
            h = random.randint(1, 9)
            param = param[1:]
            if param.startswith('a'):
                labtype = 'a'
                param = param[1:]
            elif param.startswith('b'):
                labtype = 'b'
                param = param[1:]
            else:
                labtype = random.choice('ab')

            snakes = parse_ranged_int(param, MIN_SNAKES, MAX_SNAKES)
            n = 4 * snakes + 1

            if labtype == 'a':
                # 0 h 0 0 0
                # 0 h 0 h 0
                # 0 h 0 h 0
                # 0 h 0 h 0
                # 0 0 0 h 0
                # snakes == 1  =>  n == 5

                # 0 h 0 0 0 h 0 0 0
                # 0 h 0 h 0 h 0 h 0
                # 0 h 0 h 0 h 0 h 0
                # 0 h 0 h 0 h 0 h 0
                # 0 h 0 h 0 h 0 h 0
                # 0 h 0 h 0 h 0 h 0
                # 0 h 0 h 0 h 0 h 0
                # 0 h 0 h 0 h 0 h 0
                # 0 0 0 h 0 0 0 h 0
                # snakes == 2  =>  n = 9

                first = [0] + snakes * [h, 0, 0, 0]
                middle = [0] + 2 * snakes * [h, 0]
                last = snakes * [0, 0, 0, h] + [0]
                points = [first] + (n - 2) * [middle] + [last]
            else:
                # 0 0 0 0 0
                # h h h h 0
                # 0 0 0 0 0
                # 0 h h h h
                # 0 0 0 0 0

                zs = [0] * n
                hs = [h] * (n - 1)
                points = [zs] + [hs + [0], zs, [0] + hs, zs] * snakes
        elif param.startswith('z') or param.startswith('c'):
            n = parse_ranged_int(param[1:], MIN_POINTS, MAX_POINTS)
            val = 0 if param[0] == 'z' else random.randint(1, 9)
            points = [[val] * n] * n
        else:
            n, points = gen_points(param)

        min_len, path, dirmatrix = min_path(n, points)

    with open('input.txt', 'w') as f:
        print(n, file=f)
        for line in points:
            print(*line, file=f)

    with open('expected-output.txt', 'w') as f:
        print(min_len, file=f)

    with open('comment.txt', 'w') as f:
        width = len(str(n - 1))
        align = lambda p: f'({p[0]} {p[1]})'.rjust(2 * width + 3)
        print('Кратчайший путь:', file=f)
        for offset in range(0, len(path), LINE_LEN):
            line = map(align, path[offset:offset + LINE_LEN])
            print(*line, file=f)
        print(file=f)

        path = set(path)
        print('Матрица ссылок parent:', file=f)
        for line in dirmatrix:
            line = [f'({d})' if c in path else f' {d} ' for c, d in line]
            print(*line, sep='', file=f)


class Point:
    def __init__(self, weight, x, y, dist):
        self.weight = weight
        self.x = x
        self.y = y
        self.key = dist
        self.parent = None
        self.index = -1
        self.direction = '•'

    def coords(self):
        return (self.x, self.y)


def min_path(n, points):
    inf = sum(map(sum, points)) + 1
    plus = lambda x, y: min(x + y, inf)

    def relax(from_, to, direction):
        new_dist = plus(from_.key, to.weight)
        changed = new_dist < to.key
        if changed:
            to.key = new_dist
            to.parent = from_
            to.direction = direction
        return changed

    points = [[Point(p, x, y, inf) for y, p in enumerate(line)]
              for x, line in enumerate(points)]
    points[0][0].key = points[0][0].weight

    def try_relax(v, x, y, d):
            u = points[x][y]
            if u.index != -1 and relax(v, u, d):
                queue.sieve(u.index)

    queue = dmgraphs.PriorityQueue()
    for line in points:
        for p in line:
            queue.insert(p)

    while not queue.empty():
        v = queue.extract_min()
        v.index = -1

        if v.x < n - 1:
            try_relax(v, v.x + 1, v.y, '↑')

        if v.y < n - 1:
            try_relax(v, v.x, v.y + 1, '←')

        if 0 < v.x:
            try_relax(v, v.x - 1, v.y, '↓')

        if 0 < v.y:
            try_relax(v, v.x, v.y - 1, '→')

    p = points[n-1][n-1]
    min_len = p.key
    path = []
    while True:
        path.append(p.coords())
        p = p.parent
        if p == None:
            break

    dirmatrix = [[(p.coords(), p.direction) for p in line] for line in points]

    return min_len, path[::-1], dirmatrix


if __name__ == '__main__':
    main()
