#!/usr/bin/env python3

import random
import sys


def main():
    param = sys.argv[-1]
    
    if param == 'task':
        assigns=[('a', '@', 1),
                 ('b', '@', 2),
                 ('ax', '?', 'b'),
                 ('by', '?', 'a'),
                 ('axyz', '@', 3),
                 ('axyzt', '@', 4),
                 ('axyztu', '?', 'b'),
                 ('ax', '0', None),
                 ('byz', '?', 'a'),
                 ('a', '?', 'ac')]
        graph = [GCObject(i) for i in range(5)]
        a = graph[0].fields['a'] = graph[1]
        b = graph[0].fields['b'] = graph[2]
        a.fields['x'] = b
        b.fields['y'] = a
        a.fields['x'].fields['y'].fields['z'] = graph[3]
        a.fields['x'].fields['y'].fields['z'].fields['t'] = graph[4]
        a.fields['x'].fields['y'].fields['z'].fields['t'].fields['u'] = b
        del a.fields['x']
        b.fields['y'].fields['z'] = a
        del graph[0].fields['a']
        unreach = [3, 4]
        paths = {1: 'by', 2: 'b'}
    else:
        try:
            nassigns = int(param)
            nassigns = max(1, min(nassigns, 100))
        except ValueError:
            nassigns = random.randint(1, 100)

        assigns, unreach, paths, graph = gen_program(nassigns)

    with open('input.txt', 'w') as f:
        print(len(assigns), file=f)
        for target, op, arg in assigns:
            target = '.'.join(target)
            match op:
                case '@':
                    arg = '@' + str(arg)
                case '?':
                    arg = '.'.join(arg)
                case '0':
                    arg = '0'
            print(target + '=' + arg, file=f)

    with open('expected-output.txt', 'w') as f:
        print(*unreach, file=f)

    with open('comment.txt', 'w') as f:
        for id_, path in paths.items():
            print('Объект с идентификатором', id_, 'достижим по пути',
                  '.'.join(path), file=f)

    with open('comment.dot', 'w') as f:
        print('digraph {', file=f)
        print('    rankdir=LR', file=f)
        for var, dest in graph[0].fields.items():
            print(f'    {var} [shape=rect]', file=f)
            print(f'    {var} -> {dest.id}', file=f)
        for src in graph[1:]:
            if src.id in unreach:
                print(f'    {src.id} [color=red]', file=f)
            for branch, dest in src.fields.items():
                print(f'    {src.id} -> {dest.id} [label="{branch}"]', file=f)
        print('}', file=f)


ALPHABET = 'abcdefghijklmnopqrstuvwxyz'


class GCObject:
    def __init__(self, id_):
        self.id = id_
        self.fields = {}
        self.path = None

    def random_path(self):
        if not self.fields:
            return random.choice(ALPHABET), self
        else:
            name, next_ = random.choice(list(self.fields.items()))
            if random.random() >= 0.5:
                path, next_ = next_.random_path()
                return name + path, next_
            else:
                return name, self

    def get(self, path):
        return self.fields.get(path[-1])

    def set(self, path, value):
        assert value
        self.fields[path[-1]] = value

    def reset(self, path):
        self.fields.pop(path[-1], None)


def gen_program(nassigns):
    program = []
    root = GCObject(0)
    objects = [root]

    while len(program) < nassigns:
        tpath, tobj = root.random_path()
        match random.choice('ffffffezaaaa'):
            case 'f':  # поле объекта
                spath, sobj = root.random_path()
                if tpath == spath and random.random() >= 0.2:
                    continue
                if (tobj.get(tpath) == sobj.get(spath)
                        and random.random() >= 0.5):
                    continue
                if sobj.get(spath):
                    command = (tpath, '?', spath)
                    tobj.set(tpath, sobj.get(spath))
                else:
                    continue
            case 'e':  # пустое поле объекта
                spath, sobj = root.random_path()
                if not sobj.get(spath):
                    command = (tpath, '?', spath)
                    tobj.reset(tpath)
                else:
                    continue
            case 'z':  # нулевая ссылка
                command = (tpath, '0', None)
                tobj.reset(tpath)
            case 'a':  # аллокация
                if tobj.get(tpath) and random.random() >= 0.3:
                    continue
                command = (tpath, '@', len(objects))
                objects.append(GCObject(len(objects)))
                tobj.set(tpath, objects[-1])
        if program and program[-1] == command and random.random() >= 0.2:
            continue
        program.append(command)

    queue, i = [root], 0
    root.path = ''
    while i < len(queue):
        obj = queue[i]
        i += 1

        for field, next_ in obj.fields.items():
            if next_.path is None:
                next_.path = obj.path + field
                queue.append(next_)

    unreach = [obj.id for obj in objects if obj.path is None]
    paths = {obj.id: obj.path for obj in queue}
    del paths[0]

    return program, unreach, paths, objects



if __name__ == '__main__':
    main()
