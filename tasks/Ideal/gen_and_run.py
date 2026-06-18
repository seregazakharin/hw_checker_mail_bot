#!/usr/bin/env python3

import random
import sys


MIN_ROOMS = 2
MAX_ROOMS = 100000
MIN_PASSAGES = 1
MAX_PASSAGES = 200000
MIN_COLORS = 1
MAX_COLORS = 109


def parse_ranged_int(param, min_, max_):
    if param == 'max':
        return max_

    try:
        n = int(param)
        n = min(max(min_, n), max_)
    except ValueError:
        n = random.randint(min_, max_)
    return n


def main():
    param = sys.argv[-1]
    if param == 'task':
        n = 4
        m = 6
        passages = [(1, 2, 1),
                    (1, 3, 2),
                    (3, 4, 3),
                    (2, 3, 1),
                    (2, 4, 4),
                    (3, 1, 1)]
    else:
        if '/' in param:
            n, m = param.split('/')
        else:
            n, m = 'xx'
        n = parse_ranged_int(n, MIN_ROOMS, MAX_ROOMS)
        m = parse_ranged_int(m, MIN_PASSAGES, MAX_PASSAGES)
        m = max(m, n - 1)
        m = min(m, n**2 * (MAX_COLORS // 10) // 2)

        passages = gen_passages(n, m)

    path, rooms = ideal_path(n, passages)

    with open('input.txt', 'w') as f:
        print(n, m, file=f)
        for passage in passages:
            print(*passage, file=f)

    with open('expected-output.txt', 'w') as f:
        print(len(path), file=f)
        print(*path, file=f)

    with open('comment.txt', 'w') as f:
        print('Путь между комнатами:', file=f)
        print(*rooms, sep=' → ', file=f)


def pop_random(xs):
    k = random.randrange(len(xs))
    x, xs[k] = xs[k], xs[-1]
    xs.pop()
    return x


def gen_passages(nrooms, npass):
    assert npass >= nrooms - 1

    ncolors = min(MAX_COLORS, int(npass ** 0.5) + 2)

    mm = lambda x, y: (min(x, y), max(x, y))
    randroom = lambda: random.randint(1, nrooms)
    randcolor = lambda: random.randint(1, ncolors)

    passages = {(*mm(*e), randcolor()) for e in gen_spanning_tree(nrooms)}

    while len(passages) < npass:
        passages.add((*mm(randroom(), randroom()), randcolor()))

    passages = [(f, t, c) if random.random() >= 0.5 else (t, f, c)
                for f, t, c in passages]
    return passages


def gen_spanning_tree(nrooms):
    components = [[i + 1] for i in range(nrooms)]
    edges = []

    while len(components) > 1:
        x = pop_random(components)
        y = pop_random(components)
        vx = random.choice(x)
        vy = random.choice(y)
        edges.append((vx, vy))
        x.extend(y)
        components.append(x)

    return edges


def ideal_path(nrooms, passages):
    mm = lambda x, y: (min(x, y), max(x, y))

    colors = {}
    for f, t, c in passages:
        f, t = mm(f, t)
        colors[f, t] = min(colors.get((f, t), c), c)

    rooms = [[] for _ in range(nrooms + 1)]
    for (f, t), c in colors.items():
        rooms[f].append((c, t))
        rooms[t].append((c, f))

    paths = [None] * (nrooms + 1)
    cur_wave = [(nrooms, 0)]
    path_len = 1
    while paths[1] is None:
        next_wave = []
        next_wave_paths = {}

        for room, tail in cur_wave:
            for color, neighbor in rooms[room]:
                next_tail = (path_len, color, tail)
                step = (next_tail, room)
                if paths[neighbor] is None:
                    paths[neighbor] = step
                    next_wave.append(neighbor)
                elif paths[neighbor][0] > step[0]:
                    paths[neighbor] = step
                next_wave_paths[next_tail] = None

        for order, next_tail in enumerate(sorted(next_wave_paths)):
            next_wave_paths[next_tail] = order

        cur_wave = [(room, next_wave_paths[paths[room][0]])
                    for room in next_wave]
        path_len += 1

    (path_len, color, tail), next_room = paths[1]
    min_color_path = [color]
    min_room_path = [1, next_room]
    while next_room != nrooms:
        (path_len, color, tail), next_room = paths[next_room]
        min_color_path.append(color)
        min_room_path.append(next_room)

    return min_color_path, min_room_path


if __name__ == '__main__':
    main()
