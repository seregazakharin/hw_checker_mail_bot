#!/usr/bin/env python3

import collections
import datetime
import random
import sys


MAX_FILES = 100


def adjust_range(val, min_, max_):
    return min(max(min_, val), max_)


class Unit(collections.namedtuple('Unit', 'name children pas_ts dcu_ts')):
    def __repr__(self):
        children = [child.name for child in self.children]
        return f'<Unit {self.name}, {children}, {self.pas_ts}, {self.dcu_ts}>'


class ParentListItem(collections.namedtuple('ParentListItem', 'unit parent')):
    def chain(self):
        result = set()
        current = self
        while current is not None:
            result.add(current.unit.name)
            current = current.parent
        return result


def main():
    param = sys.argv[-1]

    if param == 'task':
        lexer = Unit('lexer', [], 21, 26)
        syntree = Unit('syntree', [], 23, 25)
        parser = Unit('parser', [lexer, syntree], 30, None)
        generator = Unit('generator', [syntree], 15, 20)
        semantic = Unit('semantic', [syntree], 33, 31)
        main = Unit('main', [parser, semantic, generator], 28, None)

        units = [parser, lexer, main, generator, syntree, semantic]
        files = [("lexer.dcu",     26),
                 ("parser.pas",    30),
                 ("lexer.pas",     21),
                 ("syntree.pas",   23),
                 ("syntree.dcu",   25),
                 ("generator.dcu", 20),
                 ("semantic.pas",  33),
                 ("generator.pas", 15),
                 ("semantic.dcu",  31),
                 ("main.pas",      28)]
        cycle = False
        fired = ["main", "parser", "semantic", "generator"]
    else:
        if param.startswith('c'):
            cycle = True
            param = param.removeprefix('c')
        elif param.startswith('n'):
            cycle = False
            param = param.removeprefix('n')
        else:
            cycle = random.choice([True] * 10 + [False])

        try:
            nfiles, nfired = map(int, map(float, param.split('/')))
            nfiles = adjust_range(nfiles, 1, MAX_FILES)
            nfired = adjust_range(nfired, 0, nfiles)
        except ValueError:
            nfiles = random.randint(1, MAX_FILES)
            nfired = random.randint(0, nfiles)

        while True:
            units, fired = gen_file_tree(nfiles, nfired, cycle)
            if cycle or not nfired or len(fired) > 1:
                break

        files = [(name, ts)
                 for unit, _, pas_ts, dcu_ts in units
                 for name, ts in ([(unit + '.pas', pas_ts)]
                                  + ([(unit + '.dcu', dcu_ts)]
                                     if dcu_ts else []))]
        random.shuffle(units)
        for unit in units:
            random.shuffle(unit.children)
        random.shuffle(files)

    with open('input.txt', 'w') as f:
        print(len(units), file=f)
        max_name_len = max(len(unit.name) for unit in units)
        for unit, children, _, _ in units:
            children = [child.name for child in children]
            print(unit.ljust(max_name_len), len(children), *children, file=f)
        print(len(files), file=f)
        for filename, ts in files:
            print(filename.ljust(max_name_len + 4), ts, file=f)

    with open('expected-output.txt', 'w') as f:
        if cycle:
            print('!CYCLE', file=f)
        else:
            for unit in sorted(fired):
                print(unit + '.pas', file=f)

    if len(units) < 20:
        with open('comment.dot', 'w') as f:
            print('digraph {', file=f)
            for name, children, pas_ts, dcu_ts in units:
                print(f'    {name}',
                      f'[label="{name}.pas — {pas_ts}'
                      + (f'\\n{name}.dcu — {dcu_ts}",' if name != 'main' else '"')
                      + (f' color=red,' if name in fired else ''),
                      'shape=box, style=rounded]',
                      file=f)
                for child in children:
                    print(f'    {name} -> {child.name}', file=f)
            print('}', file=f)


def gen_file_tree(nfiles, nfired, cycle):
    ncycle = int(cycle)
    fired_cycle_idx = list(index_set(nfiles, nfired + ncycle))
    cycle_idx = fired_cycle_idx[:ncycle]
    fired_idx = fired_cycle_idx[ncycle:]

    units = [Unit('main', [], int(datetime.datetime.now().timestamp()), None)]
    parent = [None]
    leaf_index = 0
    names = {'main'}
    fired = {'main'}
    cycle_set = set()
    fired_parent = set()
    delta = lambda: random.randint(1, 10)

    while leaf_index < nfiles:
        unit_index = leaf_index
        leaf_index += 1

        unit = units[unit_index]
        parent_list_item = ParentListItem(unit, parent[unit_index])

        rest_nodes = nfiles - len(units)
        nchildren_min = 1 if leaf_index == len(units) < nfiles else 0
        nchildren_max = min(3, rest_nodes)
        nchildren = random.randint(nchildren_min, nchildren_max)
        if unit_index in cycle_idx:
            target_name = random.choice(list(parent_list_item.chain()))
            current = parent_list_item
            while True:
                cycle_set.add(current.unit.name)
                if current.unit.name == target_name:
                    unit.children.append(current.unit)
                    break
                current = current.parent

        for child_no in range(nchildren):
            child_index = len(units)
            name = random_name(names)
            unit_ts = unit.dcu_ts or unit.pas_ts

            if child_no == 0 and unit_index in fired_parent:
                if child_index in fired_idx:
                    match random.choice(('edited', 'nodcu', 'child')):
                        case 'edited':
                            pas_ts = unit_ts + delta()
                            dcu_ts = pas_ts - delta()
                            fired |= {name} | parent_list_item.chain()
                        case 'nodcu':
                            pas_ts = unit_ts + delta()
                            dcu_ts = None
                            fired |= {name} | parent_list_item.chain()
                        case 'child':
                            fired_parent.add(child_index)
                            dcu_ts = unit_ts + delta()
                            pas_ts = dcu_ts - delta()
                            fired |= parent_list_item.chain()
                else:
                    dcu_ts = unit_ts + delta()
                    pas_ts = dcu_ts - delta()
                fired |= parent_list_item.chain()
            elif child_index in fired_idx:
                match random.choice(('edited', 'nodcu', 'child', 'child', 'child', 'child')):
                    case 'edited':
                        pas_ts = unit_ts - delta()
                        dcu_ts = pas_ts - delta()
                        fired |= {name} | parent_list_item.chain()
                    case 'nodcu':
                        pas_ts = unit_ts - delta()
                        dcu_ts = None
                        fired |= {name} | parent_list_item.chain()
                    case 'child':
                        fired_parent.add(child_index)
                        dcu_ts = unit_ts - delta()
                        pas_ts = dcu_ts - delta()
            else:
                dcu_ts = unit_ts - delta()
                pas_ts = dcu_ts - delta()

            child = Unit(name, [], pas_ts, dcu_ts)
            unit.children.append(child)
            units.append(child)
            parent.append(parent_list_item)

    return units, cycle_set or fired


def index_set(nfiles, nind):
    nind = min(nfiles, nind)
    result = set()
    while len(result) < nind:
        result.add(random.randrange(nfiles))

    return result


VOWELS = list('aeiouy') + 3 * ['']
CONSONANTS = list('bcdfghjklmnpqrstvwxz') + 10 * ['']
SYLLABLES = [v + c for v in VOWELS for c in CONSONANTS if v or c]


def random_name(names):
    while True:
        name = ''
        namelen = random.randint(5, 8)
        while len(name) < namelen:
            name += random.choice(SYLLABLES)
        if name not in names:
            return name


if __name__ == '__main__':
    main()
